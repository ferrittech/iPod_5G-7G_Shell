import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_site


class BuildHelpersTest(unittest.TestCase):
    def test_slugify_is_url_safe(self):
        self.assertEqual(build_site.slugify("iPod 5G-7G Shell V5"), "ipod-5g-7g-shell-v5")

    def test_frontmatter_parses_and_preserves_body(self):
        metadata, body = build_site.parse_frontmatter("---\ntitle: Test\nexclude: true\n---\n# Body\n")
        self.assertEqual(metadata["title"], "Test")
        self.assertIs(metadata["exclude"], True)
        self.assertIn("# Body", body)

    def test_relative_image_and_link_urls(self):
        repo = {"owner": "ferrittech", "name": "demo", "branch": "main"}
        self.assertEqual(
            build_site.resolve_repo_url("images/part photo.jpg", repo, "README.md", image=True),
            "https://raw.githubusercontent.com/ferrittech/demo/main/images/part%20photo.jpg",
        )
        self.assertEqual(
            build_site.resolve_repo_url("files/model.stl", repo, "README.md", image=False),
            "https://github.com/ferrittech/demo/blob/main/files/model.stl",
        )

    def test_mixed_markdown_and_html_readme(self):
        repo = {"owner": "ferrittech", "name": "Demo", "branch": "main"}
        source = (
            '# Title\n\n<p align="center"><img src="images/a.jpg" alt="A" width="400"></p>\n\n'
            '**bold** and [file](files/b.stl)\n\n<details>\n<summary>Steps</summary>\n\n- one\n\n</details>\n\n'
            '<a href="javascript:alert(1)">bad</a><img src="x.png" onerror="alert(2)">\n\n<script>alert(3)</script>\n'
        )
        out = build_site.render_markdown(source, repo, "README.md")
        for expected in ('<p align="center">', 'width="400"', "raw.githubusercontent.com/ferrittech/Demo/main/images/a.jpg",
                         "<strong>bold</strong>", "files/b.stl", "<details>", "<summary>Steps</summary>", "<li>one</li>"):
            self.assertIn(expected, out)
        for forbidden in ("&lt;", "javascript:", "onerror", "<script", "alert(3)"):
            self.assertNotIn(forbidden, out)

    def test_readme_contents_links_match_heading_ids(self):
        repo = {"owner": "ferrittech", "name": "Demo", "branch": "main"}
        source = (
            "[a](#whats-in-this-repo) [b](#airtag-integration-v52-only) [c](#parts) [d](#parts-1)\n\n"
            "## What's in this repo\n\n## AirTag integration (V5.2 only)\n\n## Parts\n\n## Parts\n"
        )
        soup = build_site.BeautifulSoup(build_site.render_markdown(source, repo, "README.md"), "html.parser")
        targets = [a["href"][1:] for a in soup.find_all("a")]
        self.assertEqual(targets, [h["id"] for h in soup.find_all("h2")])

    def test_both_menus_link_to_the_project_page(self):
        template = '<div class="projects" id="list"></div><div class="choose" id="choose"></div>'
        project = {"repo": "Demo", "url": "/projects/demo/", "title": "Demo", "description": "d", "cover": "", "art_ne": {}}
        out = build_site.inject_project_cards(template, [project])
        self.assertEqual(out.count('href="/projects/demo/"'), 2)
        self.assertNotIn("#g/", out)

    def test_drawings_are_found_by_file_name(self):
        art = build_site.discover_art(["old/a-NE.svg", "images/a_V5.1-NE.svg", "images/a_V5.2-ne.svg", "images/a-Top.svg", "images/x.svg"])
        self.assertEqual(art["ne"], {"5.1": "images/a_V5.1-NE.svg", "5.2": "images/a_V5.2-ne.svg", "": "old/a-NE.svg"})
        self.assertEqual(build_site.latest(art["ne"]), "images/a_V5.2-ne.svg")
        self.assertEqual(art["top"], {"": "images/a-Top.svg"})

    def test_sitemap_is_valid_xml_and_has_project_urls(self):
        xml = build_site.build_sitemap([{"url": "/projects/demo/", "pushed_at": "2026-12-30T00:00:00Z"}])
        root = ET.fromstring(xml)
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = [node.text for node in root.findall("s:url/s:loc", ns)]
        self.assertIn("https://ferrittech.github.io/", locs)
        self.assertIn("https://ferrittech.github.io/projects/demo/", locs)


class EndToEndBuildTest(unittest.TestCase):
    def test_fixture_build_generates_pages_cards_downloads_and_sitemap(self):
        with tempfile.TemporaryDirectory() as temporary:
            temp = Path(temporary)
            fixtures = temp / "fixtures"
            first = fixtures / "iPod_5G-7G_Shell"
            second = fixtures / "new-project"
            (first / "images").mkdir(parents=True)
            (first / "files").mkdir()
            second.mkdir(parents=True)
            (first / "README.md").write_text(
                "---\ntitle: iPod Shell V5\ndescription: A custom iPod shell.\ncover: images/main.jpg\n---\n"
                "# iPod Shell V5\n\nA test description.\n\n![Shell](images/main.jpg)\n\n"
                "## Downloads\n\n[STL](files/shell.stl)\n\n<script>alert('bad')</script>\n",
                encoding="utf-8",
            )
            (first / "images" / "main.jpg").write_bytes(b"image fixture")
            (first / "images" / "detail.jpg").write_bytes(b"detail image fixture")
            for name in ("Shell_V5.2-NE.svg", "Shell_V5.1-NE.svg", "Shell-Top.svg"):
                (first / "images" / name).write_text("<svg xmlns='http://www.w3.org/2000/svg'/>", encoding="utf-8")
            (first / "files" / "shell.stl").write_bytes(b"model fixture")
            (second / "README.md").write_text("# New Project\n\nAnother project description.\n", encoding="utf-8")
            output = temp / "dist"
            subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "build_site.py"), "--source", str(ROOT),
                 "--output", str(output), "--fixture-dir", str(fixtures)],
                check=True, capture_output=True, text=True,
            )
            projects = json.loads((output / "projects.json").read_text(encoding="utf-8"))
            self.assertEqual(len(projects), 2)
            self.assertEqual(projects[0]["repo"], "iPod_5G-7G_Shell")
            page = (output / "projects" / "ipod-5g-7g-shell" / "index.html").read_text(encoding="utf-8")
            self.assertIn("<title>iPod Shell V5 | Ferrit Tech</title>", page)
            self.assertIn("raw.githubusercontent.com/ferrittech/iPod_5G-7G_Shell/main/images/main.jpg", page)
            self.assertIn("raw.githubusercontent.com/ferrittech/iPod_5G-7G_Shell/main/images/detail.jpg", page)
            self.assertIn("files/shell.stl", page)
            self.assertNotIn("<script>alert('bad')</script>", page)
            homepage = (output / "index.html").read_text(encoding="utf-8")
            self.assertIn('href="/projects/new-project/"', homepage)
            sitemap = ET.parse(output / "sitemap.xml")
            self.assertEqual(len(sitemap.getroot()), 4)
            self.assertTrue((output / ".nojekyll").exists())
            self.assertEqual((output / "google8ec69d9590e3e424.html").read_bytes(),
                             b"google-site-verification: google8ec69d9590e3e424.html")


if __name__ == "__main__":
    unittest.main()
