"""github.py tries a request again after a failure that may pass, and only then; a lasting outage still stops the fetch."""

import contextlib
import http.client
import io
import unittest
import urllib.error
from email.message import Message
from unittest import mock

from lcsite import github
from lcsite.config import AppProblem, FetchError


def http_error(code: int) -> urllib.error.HTTPError:
    """The error urllib raises for an answer with this status."""
    return urllib.error.HTTPError("https://x", code, "message", Message(), io.BytesIO())


class BrokenAnswer(io.BytesIO):
    """An answer that opens well and then fails while it is read, as in the timeout of 2026-12-25."""

    def __init__(self, error: Exception) -> None:
        """Keep the error that reading raises."""
        super().__init__()
        self.error = error

    def read(self, size: int | None = -1) -> bytes:
        """Raise the error instead of returning data."""
        raise self.error


class RetryTests(unittest.TestCase):
    """Each test gives the answers GitHub makes, in order; nothing goes online and nothing waits."""

    def setUp(self) -> None:
        """Replace the network, the clock and the output."""
        self.open = self.enterContext(mock.patch.object(github.OPENER, "open"))
        self.sleep = self.enterContext(mock.patch.object(github.time, "sleep"))
        self.out = self.enterContext(contextlib.redirect_stdout(io.StringIO()))

    def fetch(self, *answers: Exception | io.BytesIO, limit: int = 100) -> bytes:
        """Read one file while GitHub answers like this."""
        self.open.reset_mock()
        self.open.side_effect = answers
        return github.GitHub("").raw("o/r", "main", "a.png", limit)

    def test_a_failure_that_passes_is_tried_again_and_printed(self) -> None:
        """A timeout, a broken connection or a server error, before or during the answer, is followed by a second try."""
        for error in (TimeoutError("timed out"), urllib.error.URLError("no route"), http_error(503), ConnectionResetError("reset"),
                      BrokenAnswer(TimeoutError("The read operation timed out")), BrokenAnswer(http.client.IncompleteRead(b"x"))):
            with self.subTest(error=error):
                self.assertEqual(self.fetch(error, io.BytesIO(b"ok")), b"ok")
                self.assertEqual(self.open.call_count, 2)
        self.assertIn("a.png failed: The read operation timed out; trying again in 2 s", self.out.getvalue())

    def test_a_lasting_outage_still_stops_the_fetch(self) -> None:
        """After the last try the error is raised, naming the file; the waits are those of PAUSES."""
        tries = len(github.PAUSES) + 1
        with self.assertRaisesRegex(FetchError, "a.png failed: HTTP 502"):
            self.fetch(*[http_error(502) for _ in range(tries)])
        self.assertEqual(self.open.call_count, tries)
        self.assertEqual([call.args[0] for call in self.sleep.call_args_list], list(github.PAUSES))

    def test_an_answer_that_will_not_change_is_not_tried_again(self) -> None:
        """Not found, rate limited and too big fail at once."""
        for answer, expected in ((http_error(404), github.NotFound), (http_error(403), FetchError), (http_error(429), FetchError), (io.BytesIO(b"12345"), AppProblem)):
            with self.subTest(expected=expected), self.assertRaises(expected):
                self.fetch(answer, limit=4)
            self.assertEqual(self.open.call_count, 1)
        self.sleep.assert_not_called()


if __name__ == "__main__":
    unittest.main()
