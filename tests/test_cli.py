from contextlib import redirect_stderr, redirect_stdout
from io import BytesIO, StringIO, TextIOWrapper
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from odt2html.cli import odt2html


class OutputPathTests(TestCase):
	def test_different_inputs_cannot_replace_the_same_output(self):
		with TemporaryDirectory() as directory:
			root = Path(directory)
			sources = [root / year / 'report.odt' for year in ('2025', '2026')]
			for source in sources:
				source.parent.mkdir()
				source.write_bytes(b'Source document')
			output = root / 'report.html'
			output.write_text('Existing report', encoding='utf-8')
			args = ['odt2html', '--force', '-o', directory, *map(str, sources)]

			def write_output(source, filename, opts, console):
				Path(filename).write_text('Converted document', encoding='utf-8')

			with patch('sys.argv', args), patch.object(odt2html, 'Odt2Html', side_effect=write_output) as convert:
				with redirect_stderr(StringIO()) as errors, redirect_stdout(TextIOWrapper(BytesIO(), encoding='utf-8')):
					self.assertEqual(odt2html.main(), 1)

			convert.assert_not_called()
			self.assertIn(str(output), errors.getvalue())
			for source in sources:
				self.assertIn(str(source), errors.getvalue())
			self.assertEqual(output.read_text(encoding='utf-8'), 'Existing report')
