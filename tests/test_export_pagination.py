import unittest
import subprocess
from unittest.mock import patch
from io import BytesIO
import tempfile
from pptx import Presentation
from backend.quick_reading.export import (
    ExportDocument, ExportSection, _build_figure_section, _export_pdf, _export_pptx,
    _print_pdf, _render_print_html,
)
from backend.quick_reading.models import normalize_figure_insights

class ExportPaginationTests(unittest.TestCase):
    def test_windows_print_does_not_inherit_desktop_pipes(self):
        command = ['edge.exe', '--headless', 'file:///sample.html']
        with patch('backend.quick_reading.export.subprocess.run') as run:
            _print_pdf(command, windows=True)
        args, options = run.call_args
        self.assertIn('--no-first-run', args[0])
        self.assertIn('--disable-background-mode', args[0])
        self.assertEqual(args[0][-1], command[-1])
        for stream in ('stdin', 'stdout', 'stderr'):
            self.assertEqual(options[stream], subprocess.DEVNULL)
        self.assertEqual(options['timeout'], 120)

    def test_print_timeout_hides_local_paths(self):
        doc = ExportDocument('test.pdf', 'Report', [], '', '', '', [])
        with patch('backend.quick_reading.export.find_browser_executable', return_value='edge.exe'), \
                patch('backend.quick_reading.export._print_pdf',
                      side_effect=subprocess.TimeoutExpired(['edge.exe', 'private-path'], 120)):
            result = _export_pdf(doc)
        self.assertEqual(result.status, 504)
        self.assertIn('超时', result.payload['error'])
        self.assertNotIn('private-path', result.payload['error'])

    def test_cached_figure_text_survives_export_and_continuation_slides(self):
        text = ''.join(f'第{i:02}组的柱高依次增加，数据仅供分页测试。' for i in range(1, 81)) + 'FIGEND'
        assets = [{'id': 'f1', 'page': 4, 'label': 'Figure 1'}]
        items = [{'figure_id': 'f1', 'summary': text, 'title': '图表对照'}]
        self.assertNotIn('FIGEND', normalize_figure_insights(items, assets)[0]['summary'])
        with tempfile.TemporaryDirectory() as root:
            for key, field in [('figure_insights', 'summary'), ('core_figures', 'interpretation'),
                               ('figure_insights', 'how_to_read')]:
                content = {key: [{'figure_id': 'f1', field: text, 'title': '图表对照'}]}
                section = _build_figure_section(content, {'candidate_pages': assets}, root)
                self.assertEqual(section.cards[0].paragraphs, [text])
            doc = ExportDocument('test.pdf', 'Report', [], '', '', '', [section])
            self.assertIn(text, _render_print_html(doc))
            result = _export_pptx(doc, root, root + '/cache')
            self.assertEqual(result.status, 200)
            slides = Presentation(BytesIO(result.payload['data'])).slides
            self.assertGreater(len(slides), 2)
            bodies = [slide.shapes[-1].text for slide in list(slides)[1:]]
            self.assertIn(text, ''.join(bodies).replace('\n', ''))
            self.assertLessEqual(len(bodies[0].splitlines()), 13)
            self.assertTrue(all(len(body.splitlines()) <= 15 for body in bodies[1:]))

    def test_long_section_is_split_without_losing_end_marker(self):
        content = '长篇技术内容' * 600 + ' END-OF-REPORT'
        doc = ExportDocument('test.pdf','Long report',[], '', '', '', [ExportSection('技术细节', paragraphs=[content])])
        with tempfile.TemporaryDirectory() as root:
            result=_export_pptx(doc, root, root+'/cache')
        self.assertEqual(result.status,200)
        prs=Presentation(BytesIO(result.payload['data']))
        self.assertGreater(len(prs.slides),3)
        text=''.join(shape.text for slide in prs.slides for shape in slide.shapes if shape.has_text_frame)
        self.assertIn('END-OF-REPORT',text)
        for slide in prs.slides:
            for shape in slide.shapes:
                self.assertLessEqual(shape.top+shape.height,prs.slide_height)
