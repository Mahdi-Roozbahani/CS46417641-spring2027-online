from html.parser import HTMLParser
from pathlib import Path
import re
import unittest
from urllib.parse import urljoin, urlsplit


ROOT = Path(__file__).resolve().parents[1]
PAGES = ("course-info/course-schedule-mahdi", "resources/print-website")
LECTURES = {
    "jensen_concave_interactive.html": "optimization",
    "Lagrange_Barrier_Surface_Studio_v5_CLEAN.html": "optimization",
    "GT_Ridge_Lasso_Persistent_Interactive_Studio_v10_NO_HOVER_SPIKES.html": "regulariz",
    "GT_ROC_Threshold_Explorer_v3_CLASS_SEPARATION_RESTORED.html": "logistic regression",
    "GT_Neural_Network_Depth_Width_Explorer_v7_REAL_WORLD_EXAMPLES.html": "neural network",
}


class TopicLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.text = []
        self.in_topics = False
        self.lecture = ""

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td":
            self.in_topics = "course-schedule-table__topics" in attrs.get("class", "").split()
            self.lecture = ""
        if self.in_topics and tag == "li":
            self.text = []
        if self.in_topics and tag == "a" and "/interactive-visualization/" in attrs.get("href", ""):
            self.links.append((self.lecture, attrs))

    def handle_data(self, data):
        if self.in_topics:
            self.text.append(data)

    def handle_endtag(self, tag):
        if tag == "td":
            self.in_topics = False
        if self.in_topics and tag == "li":
            text = "".join(self.text)
            if re.search(r"\bL\d+\b", text):
                self.lecture = text.lower()


class ScheduleTests(unittest.TestCase):
    def test_visualizations_follow_their_lectures_and_open_course_files_in_new_tabs(self):
        repo = "CS46417641-spring2027-online"
        for page in PAGES:
            with self.subTest(page=page):
                parser = TopicLinks()
                parser.feed((ROOT / "docs/docs" / page / "index.html").read_text(encoding="utf-8"))
                parser.close()
                seen = []
                for lecture, attrs in parser.links:
                    url = urlsplit(urljoin(f"https://mahdi-roozbahani.github.io/{repo}/docs/{page}/", attrs["href"]))
                    name = Path(url.path).name
                    if name not in LECTURES:
                        continue
                    self.assertEqual(url.hostname, "mahdi-roozbahani.github.io")
                    self.assertEqual(url.path, f"/{repo}/files/interactive-visualization/{name}")
                    self.assertIn(LECTURES[name], lecture)
                    self.assertEqual(attrs.get("target"), "_blank")
                    self.assertTrue((ROOT / "docs/files/interactive-visualization" / name).is_file())
                    seen.append(name)
                self.assertCountEqual(seen, list(LECTURES))
