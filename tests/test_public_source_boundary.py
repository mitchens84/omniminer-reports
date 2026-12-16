"""The bridge and site must withhold every supported raw-source section."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bridge_sync
import build_site


class PublicSourceBoundary(unittest.TestCase):
    def test_purpose_led_topic_and_paragraphs_render_without_changing_lbs(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary)/'260910-REPORT-OMNIMINER.md'
            path.write_text('---\nreport_schema: 3\nlbs: 6I\ntopic_category: Society & Culture\n---\n'
                            '# Critical reading\n\n' + ('An argument can connect evidence\nto a policy conclusion.\n\n' * 12))
            report = build_site.parse_report(path)
            self.assertEqual(report['category'], 'Society & Culture')
            self.assertEqual(report['lbs'], '6I')
            html = build_site.report_page(report)
            self.assertNotIn('evidence<br', html)

    def test_each_supported_source_section_is_removed_by_both_publication_legs(self):
        for heading in ('## Full Source', '## Extracted PDF Text', '## Full Transcript',
                        '## Transcript', '## Raw Transcript'):
            with self.subTest(heading=heading), tempfile.TemporaryDirectory() as temporary:
                body = ('The author describes the proposed mechanism and the limits of its evidence. ' * 8)
                raw = '# A useful report\n\n' + body + '\n\n' + heading + '\n\nRAW_SOURCE_CANARY\n'
                projected = bridge_sync._strip_transcript(raw)
                self.assertNotIn('RAW_SOURCE_CANARY', projected)
                self.assertIn(body.strip(), projected)
                path = Path(temporary)/'260910-REPORT-OMNIMINER.md'
                path.write_text(raw)
                parsed = build_site.parse_report(path)
                self.assertNotIn('_skip', parsed)
                self.assertNotIn('RAW_SOURCE_CANARY', str(parsed))


    def test_private_goal_block_never_publishes_and_unclosed_block_withholds_report(self):
        body = ('The trial lowered the marker but did not change outcomes over five years. ' * 8)
        closed = ('---\nreport_schema: 4\n---\n# A useful report\n\n' + body +
                  '\n\n<!-- PRIVATE -->\n## For your goals\nPRIVATE_CANARY\n<!-- /PRIVATE -->\n\n## Refs\n\nok\n')
        unclosed = closed.replace('<!-- /PRIVATE -->', '')
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary)/'261216-REPORT-OMNIMINER.md'
            path.write_text(closed)
            parsed = build_site.parse_report(path)
            self.assertNotIn('_skip', parsed)
            self.assertNotIn('PRIVATE_CANARY', str(parsed))
            self.assertIn('five years', str(parsed))
            self.assertNotIn('PRIVATE_CANARY', bridge_sync._strip_transcript(closed))
            self.assertFalse(bridge_sync._private_unclosed(closed))
            path.write_text(unclosed)
            self.assertEqual(build_site.parse_report(path).get('_skip'), 'private section withheld')
            self.assertTrue(bridge_sync._private_unclosed(unclosed))
            # negative control: a report with no private block is untouched
            plain = (closed.replace('<!-- PRIVATE -->', '').replace('<!-- /PRIVATE -->', '')
                     .replace('## For your goals', '## Notes'))
            self.assertFalse(bridge_sync._private_unclosed(plain))
            path.write_text(plain)
            self.assertIn('PRIVATE_CANARY', str(build_site.parse_report(path)))


    def test_misspelt_missing_or_declared_private_sections_fail_closed_in_both_legs(self):
        body = ('The trial lowered the marker but did not change outcomes over five years. ' * 8)
        head = '---\nreport_schema: 4\npurpose: SENDER_WORDS_CANARY\nprivate_sections: {n}\n---\n# A useful report\n\n'
        cases = {
            'lowercase markers': (head.format(n=1) + body + '\n<!-- private -->\nPRIVATE_CANARY\n<!-- /private -->\n', False),
            'marker with label': (head.format(n=1) + body + '\n<!-- PRIVATE: goals -->\nPRIVATE_CANARY\n<!-- / PRIVATE -->\n', False),
            'markers forgotten': (head.format(n=1) + body + '\n## For your goals\nPRIVATE_CANARY\n', True),
            'declared, no block': (head.format(n=1) + body + '\nPRIVATE_CANARY\n', True),
            'heading outside block': (head.format(n=0) + body + '\n### For Your Goals\nPRIVATE_CANARY\n', True),
        }
        for name, (raw, withheld) in cases.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as temporary:
                path = Path(temporary)/'261216-REPORT-OMNIMINER.md'
                path.write_text(raw)
                parsed = build_site.parse_report(path)
                self.assertEqual(bridge_sync._private_unclosed(raw), withheld)
                if withheld:
                    self.assertIn('_skip', parsed)
                else:
                    self.assertNotIn('_skip', parsed)
                    self.assertNotIn('PRIVATE_CANARY', str(parsed))
                    public = bridge_sync._strip_transcript(raw)
                    self.assertNotIn('PRIVATE_CANARY', public)
                    self.assertNotIn('SENDER_WORDS_CANARY', public)
                    self.assertIn('five years', public)


if __name__ == '__main__': unittest.main()
