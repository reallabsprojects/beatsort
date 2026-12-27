"""Run existing source tests without downloading media tools or media."""
import argparse
import os
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
CORE = {
    "test_audio_genre_evidence.GenreEvidence.test_trust_and_uncertainty",
    "test_authorized_import.ImportTests.test_remote_and_list_denied",
    "test_authorized_import.ImportTests.test_symlink_skipped",
    "test_band_folders.Bands.test_boundaries",
    "test_band_folders.Bands.test_generic_and_filters",
    "test_band_folders.Bands.test_copy_canonical_destination_alias",
    "test_band_folders.Bands.test_plan_and_copy_both_widths",
    "test_genre.Genre.test_path_or_conflict_not_bpm",
    "test_metadata_rc3.MetadataRC3.test_analyze_metadata_only",
    "test_metadata_rc3.MetadataRC3.test_genre_mixed_placeholders",
    "test_metadata_rc3.MetadataRC3.test_tag_parser",
    "test_playback.Playback.test_ranges",
    "test_quality_regressions.QualityRegressions.test_band_boundaries_matrix",
    "test_quality_regressions.QualityRegressions.test_cancellation_waits_for_worker",
    "test_quality_regressions.QualityRegressions.test_placeholders_and_aliases",
    "test_release_metadata.ReleaseMetadata.test_export_version",
    "test_release_metadata.ReleaseMetadata.test_local_font_path_only",
    "test_session_security.SessionSecurity.test_cross_origin_denials_even_with_valid_session_and_csrf",
    "test_session_security.SessionSecurity.test_launch_single_use_and_cookie_required",
    "test_session_security.SessionSecurity.test_no_session_no_data_or_capability",
}


def flatten(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from flatten(test)
        else:
            yield test


def summary(message):
    print(message, flush=True)
    report = os.environ.get("GITHUB_STEP_SUMMARY")
    if report:
        with open(report, "a", encoding="utf-8") as output:
            output.write(message + "\n")


def run():
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--core-only", action="store_true")
    modes.add_argument("--media-if-present", action="store_true")
    modes.add_argument("--media-required", action="store_true")
    args = parser.parse_args()
    # All existing tests use isolated temporary directories; no input tracks are fetched.
    loader = unittest.TestLoader()
    discovered = list(flatten(loader.discover(str(ROOT / "tests"), pattern="test_*.py")))
    ids = {test.id() for test in discovered}
    if loader.errors:
        raise RuntimeError("Test discovery failed")
    if not CORE.issubset(ids):
        raise RuntimeError("Required source regressions missing: " + repr(CORE - ids))
    if args.core_only:
        selected = [test for test in discovered if test.id() in CORE]
        summary(f"Core metadata/security/copy-plan coverage: {len(selected)} tests.")
    else:
        tools = {name: shutil.which(name) for name in ("ffmpeg", "ffprobe")}
        if not all(tools.values()):
            message = ("Full media-dependent suite NOT RUN; FFmpeg/FFprobe absent. "
                       "Core tests remain the only Python CI coverage; no automatic download.")
            print(("::error::" if args.media_required else "::notice::") + message, flush=True)
            summary(message)
            return 2 if args.media_required else 0
        summary(f"Full existing source suite: {len(discovered)} tests, "
                "using existing runner FFmpeg/FFprobe (local synthetic test fixtures only).")
        selected = discovered
    result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(selected))
    summary(f"Tests run: {result.testsRun}; passed: "
            f"{result.testsRun - len(result.failures) - len(result.errors) - len(result.skipped)}; "
            f"skipped: {len(result.skipped)}; failures: {len(result.failures)}; errors: {len(result.errors)}.")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(run())
