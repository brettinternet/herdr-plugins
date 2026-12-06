from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).with_name("sync.py")
spec = importlib.util.spec_from_file_location("pane_title_sync", SCRIPT)
pane_title_sync = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(pane_title_sync)


class PaneTitleSyncTest(unittest.TestCase):
    def test_uses_process_name_when_title_metadata_is_whitespace(self) -> None:
        pane = {
            "pane_id": "w1:p1",
            "label": " \t",
            "agent": " ",
            "display_agent": "\n",
            "terminal_title_stripped": " \t",
        }

        with (
            mock.patch.object(
                pane_title_sync, "foreground_process_name", return_value="zsh"
            ) as process_name,
            mock.patch.object(pane_title_sync, "herdr_request") as request,
        ):
            pane_title_sync.sync_pane(pane)

        process_name.assert_called_once_with("w1:p1")
        request.assert_called_once_with(
            "pane.report_metadata",
            {
                "pane_id": "w1:p1",
                "source": pane_title_sync.SOURCE,
                "title": "zsh",
                "tokens": {pane_title_sync.OWNERSHIP_TOKEN: "1"},
            },
        )

    def test_does_not_use_process_name_when_terminal_title_is_nonblank(self) -> None:
        self.assertFalse(
            pane_title_sync.needs_process_name(
                {"terminal_title_stripped": " shell "}
            )
        )


if __name__ == "__main__":
    unittest.main()
