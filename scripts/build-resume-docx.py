#!/usr/bin/env python3
"""Build the editable, single-column resume from resume/resume.html with python-docx.

Keep contacts, dates and links in the reading order of the body. Right-aligned
tabs place the dates at the margin without splitting a project across cells.
"""
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from docx import Document
from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Mm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'resume' / 'resume.html'
OUTPUT = ROOT / 'resume.docx'
FONTS = ROOT / 'resume' / 'fonts' / 'ttf'

INK, SECONDARY, BLUE = '101014', '424855', '2922CB'
DISPLAY, BODY, SERIF = 'Oswald', 'Roboto', 'Forum'
EMBED = {SERIF: {'Regular': 'Forum-Regular.ttf'}, DISPLAY: {'Bold': 'Oswald-Bold.ttf'}, BODY: {'Regular': 'Roboto-Regular.ttf', 'Bold': 'Roboto-Bold.ttf'}}


def text(el):
    return ' '.join(''.join(el.itertext()).split())


def styles(doc):
    # Remove the default theme fonts and the built-in Title border. Preserve
    # outline levels, list numbering and keep-with-next on the native styles.
    for name, font, size, leading, bold, color in [
        ('Normal', BODY, 10.5, 13.5, False, INK),
        ('Title', SERIF, 31, 36, False, 'FFFFFF'),
        ('Heading 1', DISPLAY, 13.5, 21, True, INK),
        ('Heading 2', BODY, 13, 17, True, INK),
        ('List Bullet', BODY, 10.5, 13.5, False, INK),
    ]:
        style = doc.styles[name]
        for prop in style.element.xpath('./w:rPr | ./w:pPr/w:pBdr | ./w:pPr/w:contextualSpacing'):
            prop.getparent().remove(prop)
        style.font.name, style.font.size, style.font.bold = font, Pt(size), bold
        style.font.color.rgb = RGBColor.from_string(color)
        style.font.all_caps = name in ('Title', 'Heading 1')
        fmt = style.paragraph_format
        fmt.line_spacing, fmt.space_before, fmt.space_after = Pt(leading), Pt(0), Pt(0)
    doc.styles['Normal'].paragraph_format.tab_stops.add_tab_stop(
        doc.sections[0].page_width - doc.sections[0].left_margin - doc.sections[0].right_margin,
        WD_TAB_ALIGNMENT.RIGHT)
    lang = OxmlElement('w:lang')
    lang.set(qn('w:val'), 'ru-RU')
    doc.styles['Normal'].element.rPr.append(lang)


def paragraph(doc, style='Normal', before=0, leading=None):
    p = doc.add_paragraph(style=style)
    p.paragraph_format.space_before = Pt(before)
    if leading:
        p.paragraph_format.line_spacing = Pt(leading)
    return p


def small(p, value, bold=False, color=SECONDARY):
    """Secondary text, even when it shares the line with a heading."""
    r = p.add_run(value)
    r.font.name, r.font.size, r.font.bold = BODY, Pt(10), bold
    r.font.color.rgb, r.font.all_caps = RGBColor.from_string(color), False
    return r


def links(p, items, *, separator='   ·   '):
    for i, a in enumerate(items):
        if i:
            small(p, separator)
        h = OxmlElement('w:hyperlink')
        h.set(qn('r:id'), p.part.relate_to(a.attrib['href'], RT.HYPERLINK, is_external=True))
        h.append(small(p, text(a), bold=True, color=BLUE)._r)
        p._p.append(h)


def shade(target, fill):
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), fill)
    target.insert_element_before(shd, 'w:spacing', 'w:ind', 'w:jc')


def inline(p, el, tint=None):
    """Preserve inline emphasis, including a metric in the middle of a sentence."""
    if el.text:
        p.add_run(el.text)
    for child in el:
        if child.tag != 'strong':
            raise ValueError(f'Unsupported inline element: {child.tag}')
        strong = p.add_run(text(child))
        strong.bold = True
        if tint:
            shade(strong._r.get_or_add_rPr(), tint)
        if child.tail:
            p.add_run(child.tail)


def borders(p, **edges):
    frame = OxmlElement('w:pBdr')
    for edge, (color, width, space) in edges.items():
        border = OxmlElement(f'w:{edge}')
        for attr, value in (('val', 'single'), ('sz', width * 8), ('space', space), ('color', color)):
            border.set(qn('w:' + attr), str(value))
        frame.append(border)
    p._p.get_or_add_pPr().insert_element_before(frame, 'w:shd', 'w:tabs', 'w:spacing')


def crest(p, width):
    """Anchor the decorative mark to the name. The text stays editable and in reading order."""
    # Word includes the frame in a paragraph's position and rounds its outer edge.
    picture = p.add_run().add_picture(str(SOURCE.with_name('crest.png')), width=Pt(118), height=Pt(76.6))
    inline = picture._inline
    anchor = parse_xml(f'''
        <wp:anchor {nsdecls('wp')} distT="0" distB="0" distL="0" distR="0"
            simplePos="0" relativeHeight="1" behindDoc="0" locked="0" layoutInCell="1" allowOverlap="1">
          <wp:simplePos x="0" y="0"/>
          <wp:positionH relativeFrom="margin"><wp:posOffset>{width + Pt(18.5) - picture.width}</wp:posOffset></wp:positionH>
          <wp:positionV relativeFrom="paragraph"><wp:posOffset>{Pt(0.5)}</wp:posOffset></wp:positionV>
          <wp:extent cx="{picture.width}" cy="{picture.height}"/>
          <wp:wrapNone/>
        </wp:anchor>''')
    for tag in ('wp:docPr', 'wp:cNvGraphicFramePr', 'a:graphic'):
        anchor.append(inline.find(qn(tag)))
    inline.getparent().replace(inline, anchor)


def header(doc, head, width):
    name = paragraph(doc, 'Title')
    name.add_run(text(head.find('.//h1')))
    crest(name, width)
    position = paragraph(doc, leading=18)
    role = position.add_run(text(head.find('.//p[@class="role"]')))
    role.bold, role.font.size = True, Pt(14)
    role.font.color.rgb = RGBColor.from_string('FFC400')
    small(position, '    |    ', color='ACAFBD')
    small(position, text(head.find('.//p[@class="location"]')), color='F6F6FE')
    for p in (name, position):
        borders(p, top=(INK, 1, 11), left=(INK, 1, 16), bottom=(INK, 1, 11), right=(INK, 1, 16))
        shade(p._p.get_or_add_pPr(), INK)
    links(paragraph(doc, before=7), head.findall('nav/a'), separator='  ·  ')
    paragraph(doc, before=8).add_run(text(head.find('p[@class="lede"]')))


def project(doc, case, palette):
    key = case.attrib['data-color']
    p = paragraph(doc, 'Heading 2')
    borders(p, left=(palette[key], 7, 6))
    label = p.add_run(text(case.find('.//h3')))
    label.font.color.rgb = RGBColor.from_string(palette[key + '-ink'])
    desc = p.add_run('  ' + text(case.find('.//span[@class="description"]')) + '\t')
    desc.bold, desc.font.size = False, Pt(11.5)
    small(p, text(case.find('.//span[@class="year"]')), bold=True)

    meta = case.find('div[@class="row meta"]')
    p = paragraph(doc, before=1)
    small(p, text(meta.find('p')))
    if meta.findall('.//a'):
        p.add_run('\t')
        links(p, meta.findall('.//a'))
    p.paragraph_format.keep_with_next = True
    items = case.findall('ul/li')
    for i, item in enumerate(items):
        bullet = paragraph(doc, 'List Bullet', before=2 if i else 3)
        inline(bullet, item, palette.get(key + '-tint'))
        if i == len(items) - 1:
            bullet.paragraph_format.space_after = Pt(10)


def build():
    source = SOURCE.read_text(encoding='utf-8')
    palette = dict(re.findall(r'--([a-z-]+):\s*#([\da-fA-F]{6})', source))
    page = ET.fromstring(re.search(r'<main\b.*?</main>', source, re.S).group())
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Mm(16)
    sec.top_margin, sec.bottom_margin = Mm(8), Mm(13)
    styles(doc)
    doc.core_properties.title = re.search(r'<title>(.*?)</title>', source).group(1)
    doc.core_properties.author = text(page.find('.//h1'))
    doc.core_properties.comments = ''
    header(doc, page.find('header'), sec.page_width - sec.left_margin - sec.right_margin)

    for section in page.findall('section'):
        p = paragraph(doc, 'Heading 1', before=11)
        p.add_run(text(section.find('h2')) + '  ')
        p.paragraph_format.tab_stops.add_tab_stop(
            sec.page_width - sec.left_margin - sec.right_margin,
            WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.LINES)
        small(p, '\t', color='9797A4')
        p.paragraph_format.space_after = Pt(5)

        if section.attrib['class'] == 'projects':
            for case in section.findall('article'):
                project(doc, case, palette)
        elif section.attrib['class'] == 'skills':
            for index, row in enumerate(section.findall('p')):
                label = row.find('strong')
                p = paragraph(doc, before=3 if index else 0)
                p.paragraph_format.tab_stops.add_tab_stop(Pt(91))
                p.add_run(label.text + '\t').bold = True
                p.add_run(label.tail.strip())
        elif section.attrib['class'] == 'education':
            for index, row in enumerate(section.findall('div')):
                p = paragraph(doc, before=3 if index else 0)
                inline(p, row.find('p'))
                small(p, '\t' + text(row.find('span')), bold=True)
            inline(paragraph(doc, before=3), section.find('p[@class="honours"]'))
        else:
            raise ValueError(f'Unknown section: {section.attrib}')

    doc.save(OUTPUT)
    embed_fonts()


def embed_fonts():
    """Packs the four faces into the file the way Google Docs does: whole TTFs under an all-zero key, which leaves them unobfuscated."""
    src = zipfile.ZipFile(OUTPUT)
    parts = {n: src.read(n) for n in src.namelist()}
    src.close()

    W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    R_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    rels, fonts, n = [], [], 0
    for name, styles in EMBED.items():
        embeds = ''
        for style, file in styles.items():
            n += 1
            parts[f'word/fonts/{file}'] = (FONTS / file).read_bytes()
            rels.append(f'<Relationship Id="rId{n}" Type="{R_NS}/font" Target="fonts/{file}"/>')
            embeds += f'<w:embed{style} w:fontKey="{{00000000-0000-0000-0000-000000000000}}" r:id="rId{n}" w:subsetted="0"/>'
        fonts.append(f'<w:font w:name="{name}"><w:charset w:val="CC"/><w:family w:val="auto"/>{embeds}</w:font>')
    parts['word/fontTable.xml'] = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:fonts xmlns:w="{W_NS}" xmlns:r="{R_NS}">' + ''.join(fonts) + '</w:fonts>').encode()
    parts['word/_rels/fontTable.xml.rels'] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + ''.join(rels) + '</Relationships>').encode()

    # python-docx's template ships a stock thumbnail, which Finder would show instead of the resume.
    parts.pop('docProps/thumbnail.jpeg', None)
    parts['_rels/.rels'] = re.sub(rb'<Relationship [^>]*thumbnail[^>]*/>', b'', parts['_rels/.rels'])
    types = parts['[Content_Types].xml'].decode()
    types = re.sub(r'<Default Extension="jpeg"[^>]*/>', '', types) if not any(n.endswith('.jpeg') for n in parts) else types
    if 'Extension="ttf"' not in types:
        types = types.replace('<Default ', '<Default Extension="ttf" ContentType="application/x-font-ttf"/><Default ', 1)
    parts['[Content_Types].xml'] = types.encode()
    settings = parts['word/settings.xml'].decode()
    if 'embedTrueTypeFonts' not in settings:
        # After zoom and before everything that follows it in the schema.
        settings = re.sub(r'(<w:zoom[^>]*/>)', r'\1<w:embedTrueTypeFonts/>', settings, count=1)
        assert 'embedTrueTypeFonts' in settings, 'settings.xml has no zoom to anchor on'
    parts['word/settings.xml'] = settings.encode()
    doc_rels = parts['word/_rels/document.xml.rels'].decode()
    if 'fontTable' not in doc_rels:
        doc_rels = doc_rels.replace('</Relationships>', f'<Relationship Id="rIdFonts" Type="{R_NS}/fontTable" Target="fontTable.xml"/></Relationships>')
        parts['word/_rels/document.xml.rels'] = doc_rels.encode()
        types = parts['[Content_Types].xml'].decode()
        if '/word/fontTable.xml' not in types:
            types = types.replace('</Types>', '<Override PartName="/word/fontTable.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.fontTable+xml"/></Types>')
        parts['[Content_Types].xml'] = types.encode()

    with zipfile.ZipFile(OUTPUT, 'w', zipfile.ZIP_DEFLATED) as out:
        for name, data in parts.items():
            out.writestr(name, data)


if __name__ == '__main__':
    sys.exit(build())
