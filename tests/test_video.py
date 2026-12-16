"""Local, disposable integration tests. No network, project scripts or user footage."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "skills/video-library/scripts"))
import prepare
import versions
import video


class Workspace(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.path = self.root / "plan.json"
        self.out = self.root / "review"
        self.movie = self.out / "edit.mp4"
        self.plan = dict(width=160, height=128, fps=30, clips=[
            dict(source="wide clip.mp4", start=0, frames=30)
        ])

    def save(self):
        self.path.write_text(json.dumps(self.plan), encoding="utf-8")
        return self.path


class Safety(Workspace):
    def test_bad_fields_do_not_reach_ffmpeg(self):
        for change in [dict(fps=True), dict(width=111), dict(fps="1/0"), dict(fps=30.0),
                       dict(rate=24), dict(clips=[])]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.path.write_text(json.dumps({**self.plan, **change}), encoding="utf-8")
                video.read_plan(self.path)
        self.path.write_text('{"width":12,"width":14}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            video.read_plan(self.path)

    def test_paths_cannot_escape(self):
        (self.root / "link").symlink_to(self.root.parent, target_is_directory=True)
        for source in ["../film.mp4", "/film.mp4", "link/film.mp4", "https://example.com/film.mp4"]:
            with self.subTest(source=source), self.assertRaises((OSError, ValueError)):
                self.plan["clips"][0]["source"] = source
                video.read_plan(self.save())

    def test_mismatched_runtime_rejected_before_creation(self):
        gsap = self.root / prepare.GSAP
        gsap.parent.mkdir(parents=True)
        gsap.write_text("not the tested package", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "GSAP differs"):
            prepare.prepare(self.root, self.out)
        self.assertFalse(self.out.exists())

    def test_version_inventory(self):
        package = {"dependencies": {"remotion": "4.0.409", "@remotion/media": "4.0.550",
                                    "other": "latest"}}
        (self.root / "package.json").write_text(json.dumps(package))
        packages = {"node_modules/" + k: {"version": v} for k, v in package["dependencies"].items()}
        (self.root / "package-lock.json").write_text(json.dumps({"packages": packages}))
        local = self.root / "node_modules/remotion"
        local.mkdir(parents=True)
        (local / "package.json").write_text('{"version":"4.0.550"}')
        result = versions.inventory(self.root)
        self.assertEqual(set(result["direct"]), {"remotion", "@remotion/media"})
        self.assertEqual(len(result["warnings"]), 3)


def ff(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-n", *args], check=True, timeout=60)


class Render(Workspace):
    def setUp(self):
        super().setUp()
        self.clip = self.root / "wide clip.mp4"
        ff("-f", "lavfi", "-i", "testsrc2=size=192x108:rate=25:duration=2",
           "-f", "lavfi", "-i", "sine=sample_rate=44100:duration=2",
           "-af", "volume=0:enable='between(t,0.6,1.4)'", "-c:v", "libx264", "-c:a", "aac", self.clip)

    def render(self, font=None):
        return video.render(self.save(), self.out, font)

    def test_mixed_frame_rates_and_silent_clip(self):
        observed = video.analyse(self.clip)["observations"]
        self.assertTrue(any("silence_start" in line for line in observed))
        shutil.copyfile(ROOT / "examples/signal.mp4", self.root / "silent.mp4")
        self.plan.update(width=180, height=320, fps="30000/1001")
        self.plan["clips"] = [
            dict(source=self.clip.name, start=.08, frames=30, fit="cover", x=.2, gain_db=-4),
            dict(source="silent.mp4", start=2, frames=35),
            dict(source=self.clip.name, start=.7, frames=32),
        ]
        result = self.render()
        self.assertEqual(result["frames"], 97)
        self.assertTrue({29, 30, 64, 65}.issubset(result["proof_frames"]))
        self.assertTrue(video.verify(self.movie, self.path)["recorded_hashes_checked"])
        silent = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", "1.15", "-i", self.movie,
                                          "-t", "0.6", "-map", "0:a", "-f", "s16le", "-"])
        self.assertTrue(len(silent) > 48000 and not any(silent))
        with self.assertRaisesRegex(ValueError, "new output"):
            self.render()

    def test_no_audio_soft_track_and_changed_plan(self):
        cue = {"from": 3, "to": 29, "text": "Blå himmel.\nHei!"}
        self.plan.update(audio="mute", captions=[cue], caption_mode="soft")
        self.assertFalse(self.render()["audio"])
        report = video.verify(self.movie, self.path)
        self.assertTrue(report["recorded_hashes_checked"])
        self.plan["clips"][0]["start"] = .3
        with self.assertRaisesRegex(ValueError, "Plan differs"):
            video.verify(self.movie, self.save())
        # A separate copy has no report. Even a matching replacement sidecar must
        # not hide a difference between planned cues and the actual encoded track.
        duplicate = self.root / "separate.mp4"
        shutil.copyfile(self.movie, duplicate)
        cue.update(text="Different", to=28)
        duplicate.with_suffix(".srt").write_text(video.subtitles([cue], 30))
        with self.assertRaisesRegex(ValueError, "Subtitle text or timing"):
            video.verify(duplicate, self.save())

    def test_wrong_movie_or_sidecar(self):
        self.plan.update(captions=[{"from": 0, "to": 30, "text": "Hello"}])
        self.render()
        self.movie.with_suffix(".srt").write_text("wrong")
        with self.assertRaisesRegex(ValueError, "Sidecar"):
            video.verify(self.movie, self.path)
        with self.movie.open("ab") as out:
            out.write(b"changed")
        with self.assertRaisesRegex(ValueError, "Movie differs"):
            video.verify(self.movie, self.path)

    def test_caption_fit_and_burn(self):
        self.plan.update(caption_mode="burn", captions=[{"from": 1, "to": 29, "text": "Hi"}])
        with self.assertRaisesRegex(ValueError, "font"):
            self.render()
        font = next((p for p in map(Path, ["/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]) if p.is_file()), None)
        if not font or not importlib.util.find_spec("PIL"):
            self.skipTest("Pillow and a test font required")
        self.plan["captions"][0]["text"] = "XXXXXXXXXXXXXXX"
        with self.assertRaisesRegex(ValueError, "fit the frame"):
            self.render(font)
        self.assertFalse(self.out.exists())
        self.plan["captions"][0]["text"] = "Hi"
        self.assertTrue(self.render(font)["decoded"])
        self.assertIn(1, json.loads((self.out / "report.json").read_text())["proof_frames"])

    def test_long_proof_expression(self):
        self.plan.update(audio="mute", clips=[dict(source=self.clip.name, start=0, frames=2)] * 64)
        self.assertEqual(len(self.render()["proof_frames"]), 128)
        self.assertEqual(len(list((self.out / "frames").glob("*.jpg"))), 128)

    def test_no_invalid_ranges(self):
        self.plan["clips"][0]["start"] = 1.9
        with self.assertRaisesRegex(ValueError, "outside"):
            self.render()
        self.plan["clips"][0]["start"] = 0
        self.plan.update(captions=[{"from": 0, "to": 21, "text": "One"},
                                   {"from": 20, "to": 25, "text": "Two"}])
        with self.assertRaises(ValueError):
            self.render()
        self.assertFalse(self.out.exists())

    def test_offset_audio_rejected(self):
        self.render()
        late = self.root / "late.mp4"
        ff("-i", self.movie, "-itsoffset", "0.5", "-i", self.movie,
           "-map", "0:v:0", "-map", "1:a:0", "-c", "copy", late)
        with self.assertRaisesRegex(ValueError, "Audio timing"):
            video.verify(late, self.path)

    def test_irregular_timestamps_rejected(self):
        self.render()
        irregular = self.root / "irregular.mp4"
        ff("-i", self.movie, "-vf", r"settb=expr=1/60,setpts=2*N+if(eq(N\,15)\,1\,0)",
           "-fps_mode", "vfr", "-enc_time_base:v", "1:60", "-c:v", "libx264", "-c:a", "copy", irregular)
        with self.assertRaisesRegex(ValueError, "timestamp"):
            video.verify(irregular, self.path)


if __name__ == "__main__":
    unittest.main()
