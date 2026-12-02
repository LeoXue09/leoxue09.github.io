#!/usr/bin/env python3
"""Build the Chinese publication page from the public English HTML and DOI translations."""

from html import escape, unescape
import json
from pathlib import Path
import re


SITE = Path(__file__).resolve().parents[1]
PAPERS = re.compile(r'<article class="paper" .*?</article>', re.DOTALL)
FRAMES = re.compile(r'<figure class="paper-frame" data-version="([^"]+)".*?</figure>', re.DOTALL)

LABELS = {
    "All": "全部",
    "Disease": "疾病",
    "Tracer family": "示踪剂类别",
    "Technique": "技术",
    "Target": "靶点",
    "Ligand type": "配体类型",
    "Song’s role": "薛嵩的署名角色",
    "Year": "年份",
    "Amyloidosis": "淀粉样变性",
    "Aortic stenosis": "主动脉瓣狭窄",
    "Cancer": "恶性肿瘤",
    "Cardiomyopathy": "心肌病",
    "Chronic kidney disease": "慢性肾病",
    "Coronary artery disease": "冠状动脉疾病",
    "Coronavirus infection": "冠状病毒感染",
    "Lung cancer": "肺癌",
    "Lymphoma": "淋巴瘤",
    "Multiple myeloma": "多发性骨髓瘤",
    "Multiple sclerosis": "多发性硬化",
    "NMOSD": "视神经脊髓炎谱系疾病（NMOSD）",
    "Prostate cancer": "前列腺癌",
    "Systemic sclerosis": "系统性硬化症",
    "Technical": "技术方法",
    "Thyroid cancer": "甲状腺癌",
    "Amyloid": "淀粉样蛋白",
    "Bone-seeking": "亲骨示踪剂",
    "Dopaminergic": "多巴胺能示踪剂",
    "AI PET reconstruction": "AI PET 图像重建",
    "Body composition": "体成分分析",
    "CT-free": "无 CT 成像",
    "Dose prediction": "剂量预测",
    "Dose reduction": "剂量降低",
    "Dosimetry": "剂量学",
    "Drug discovery": "药物发现",
    "Dual-tracer fusion": "双示踪剂融合",
    "Image translation": "图像域转换",
    "Immune profiling": "免疫表型分析",
    "Optical coherence tomography": "光学相干断层成像",
    "Organ networks": "器官网络",
    "PET biomarkers": "PET 生物标志物",
    "PET kinetics": "PET 动力学",
    "PET staging": "PET 分期",
    "Radioligand therapy": "放射性配体治疗",
    "Radiomics": "影像组学",
    "Scanner design": "扫描仪设计",
    "Coronavirus proteases": "冠状病毒蛋白酶",
    "First / co-first": "第一作者／共同第一作者",
    "Corresponding": "通讯作者",
    "Last": "末位作者",
    "Co-author": "合著者",
    "Co-first author": "共同第一作者",
    "First author": "第一作者",
    "Corresponding author": "通讯作者",
    "Last author": "末位作者",
    "Journal article": "期刊论文",
    "Editorial commentary": "编者评论",
    "Conference paper": "会议论文",
    "Published online": "已在线发表，正式版本待刊",
    "AI visual abstract": "AI 图形摘要",
    "AI illustration": "AI 示意图",
    "Published · Graphical abstract": "已发表 · 图形摘要",
    "Published · Visual abstract": "已发表 · 可视化摘要",
    "Author figure · Self-ensembling framework": "作者提供的图 · 自集成框架",
    "Author manuscript · Figure 1": "作者手稿 · 图 1",
    "Publisher source": "出版方来源",
    "Figure source": "图片来源",
    "Publisher correction": "出版方勘误",
    "Reuse terms": "转载条款",
    "Published Figure 5": "已发表的图 5",
    "Xue et al., CC BY 4.0, resized": "Xue 等，CC BY 4.0，已调整尺寸",
}

RESEARCH_TOPICS = {
    "PET reconstruction": "PET 图像重建",
    "Low-dose and fast imaging": "低剂量与快速成像",
    "CT-free PET": "无 CT 的 PET 成像",
    "Pre-therapy dose prediction": "治疗前剂量预测",
    "Radiopharmaceutical therapy and dosimetry": "放射性药物治疗与剂量学",
    "Dual-tracer PET in oncology": "双示踪剂 PET 肿瘤成像",
    "Whole-body metabolism and organ networks": "全身代谢与器官网络",
    "Cardiovascular and fibrotic disease imaging": "心血管与纤维化疾病成像",
    "Amyloidosis and amyloid imaging": "淀粉样变性与淀粉样蛋白成像",
    "Cancer staging and body composition": "肿瘤分期与体成分分析",
    "Neuroimaging and retinal biomarkers": "神经影像与视网膜生物标志物",
    "Quantitative PET and instrumentation": "定量 PET 与仪器技术",
    "Metabolism and immunity": "代谢与免疫",
    "Drug discovery": "药物发现",
}

UI = {
    'aria-label="Jump to publication group"': 'aria-label="跳转至成果分组"', 
    'lang="en"><head>': 'lang="zh-CN"><head>',
    "Song Xue · Published work": "薛嵩 · 研究成果",
    "Song Xue’s publications in molecular imaging, nuclear medicine and medical AI. Browse by authorship, disease, tracer family and technique.": "浏览薛嵩在分子影像、核医学与医学人工智能领域的研究成果，支持按署名角色、疾病、示踪剂类别和技术筛选。",
    "Skip to publications": "跳到成果列表",
    'aria-label="Primary"': 'aria-label="主导航"',
    ">Song Xue</a>": ">薛嵩</a>",
    ">Publications</a>": ">研究成果</a>",
    'aria-label="Light mode"': 'aria-label="浅色模式"',
    ">Dark</span>": ">深色</span>",
    ">Light</span>": ">浅色</span>",
    ">Published work</h1>": ">研究成果</h1>",
    "Molecular imaging, nuclear medicine and medical AI": "分子影像、核医学与医学人工智能",
    ">Publications by year</figcaption>": ">年度发表成果</figcaption>",
    ">Publication library</h2>": ">成果列表</h2>",
    'aria-label="Use AI illustrations for all publications"': 'aria-label="显示 AI 示意图"',
    ">Published figures</span>": ">论文原图</span>",
    ">AI illustrations</span>": ">AI 示意图</span>",
    'aria-label="Card view"': 'aria-label="卡片视图"',
    ">List</span>": ">列表</span>",
    ">Cards</span>": ">卡片</span>",
    'aria-label="Group publications by year"': 'aria-label="按发表年份分组"',
    ">By topic</span>": ">按主题</span>",
    ">By year</span>": ">按年份</span>",
    ">Search publications<input": ">搜索成果<input",
    'placeholder="Title, author, journal or DOI"': 'placeholder="中文或英文标题、作者、期刊或 DOI"',
    "Clear filters": "清除筛选",
    "No publications match these filters.": "没有符合筛选条件的成果。",
    'aria-label="Close figure"': 'aria-label="关闭图片"',
    ">Close</button>": ">关闭</button>",
    "Song Xue · Publications": "薛嵩 · 研究成果",
    "Back to library": "返回成果列表",
    'href="site.css"': 'href="../site.css"',
    'src="site.js"': 'src="../site.js"',
    'hreflang="en" href="index.html"': 'hreflang="en" href="../index.html"',
    'hreflang="zh-CN" href="zh/index.html"': 'hreflang="zh-CN" href="index.html"',
    'href="zh/index.html" hreflang="zh-CN" lang="zh-CN" data-language-switch>简体中文': 'href="../index.html" hreflang="en" lang="en" data-language-switch>EN',
}

GENERATED_CREDITS = {
    "Illustrated with OpenAI ImageGen. Study design and interpretation refer to this publication.": "使用 OpenAI ImageGen 绘制。研究设计和结果解读以论文为准。",
    "Uses a shared conceptual illustration. Study design and interpretation refer to this publication.": "沿用主题相关的概念示意图。研究设计和结果解读以论文为准。",
    "AI-generated conceptual illustration": "AI 生成的概念示意图",
}

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def translated_label(value):
    clean = unescape(value)
    if clean == "Author’s selection · Graphical abstract":
        return "作者选图 · 图文摘要"
    if clean == "Graphical abstract":
        return "图文摘要"
    if match := re.fullmatch(r'Author’s selection · Figure (\d+)', clean):
        return f"作者选图 · 图 {match[1]}"
    if match := re.fullmatch(r'Also selected · Figure (\d+)', clean):
        return f"作者另选 · 图 {match[1]}"
    if clean in LABELS:
        return escape(LABELS[clean])
    if match := re.fullmatch(r'Published · Figure (\d+)', clean):
        return f"已发表 · 图 {match[1]}"
    if match := re.fullmatch(r'Authors \((\d+)\)', clean):
        return f"作者（{match[1]} 位）"
    return value


def translate_date(value):
    if match := re.fullmatch(r'(?:(\d{1,2}) )?([A-Z][a-z]{2}) (\d{4})', value):
        day, month, year = match.groups()
        result = f"{year} 年 {MONTHS.index(month) + 1} 月"
        return f"{result} {day} 日" if day else result
    if re.fullmatch(r'\d{4}', value):
        return f"{value} 年"
    raise ValueError(f"Unexpected publication date: {value}")


def doi_for_paper(paper):
    return re.search(r'<p class="links"><a [^>]+>DOI ([^<]+)</a>', paper)[1].lower()


def tag_paper_for_search(paper, record):
    labels = re.findall(r'<span class="(?:topic [^"]+|role [^"]*)"(?: title="[^"]+")?>([^<]+)', paper)
    localized_labels = ' '.join(unescape(translated_label(label)) for label in labels)
    paper = re.sub(r' data-alternate-(?:title|labels)="[^"]*"', '', paper, count=2)
    attributes = f' data-alternate-title="{escape(record["title"])}" data-alternate-labels="{escape(localized_labels)}"'
    return paper.replace('<article class="paper"', '<article class="paper"' + attributes, 1)


def localized_credit(credit, record, version, english_title):
    if "This research was originally published in JNM." in credit:
        # Keep the publisher's required attribution verbatim as well as its translation.
        return f'<p>{escape(record["originalCredit"])}</p><p lang="en">{credit}</p>'
    if version == 'original' and record.get('originalCredit'):
        source_link = credit.find('<a ')
        links = credit[source_link:] if source_link >= 0 else ''
        title_citation = f' <span lang="en">{english_title}.</span>' if english_title in credit else ''
        return f'<p>{escape(record["originalCredit"])}{title_citation} {links}</p>'
    localized = GENERATED_CREDITS.get(credit.strip(), credit)
    return f'<p>{localized}</p>'


def translate_figure(match, record, english_title):
    version = match[1]
    figure = match[0]
    alt_key = 'originalAlt' if version == 'original' else 'aiAlt'
    summary = translated_label(re.search(r'<summary>([^<]+)</summary>', figure)[1])
    aria = f"放大图片：{unescape(summary)}，{record['title']}"
    figure = re.sub(r' aria-label="[^"]+"', f' aria-label="{escape(aria)}"', figure, count=1)
    figure = re.sub(r' alt="[^"]*"', f' alt="{escape(record[alt_key])}"', figure, count=1)
    figure = re.sub(r'<summary>[^<]+</summary>', f'<summary>{summary}</summary>', figure, count=1)
    figure = re.sub(r'<p>(.*?)</p>', lambda credit: localized_credit(credit[1], record, version, english_title), figure, count=1)
    if version == 'generated':
        figure = figure.replace('</details>', f'<p>{escape(record["summary"])}</p></details>', 1)
    return figure


def translate_paper(paper, record):
    title = re.search(r'(<h3><a [^>]+>)([^<]+)(</a></h3>)', paper)
    if title is None:
        raise ValueError(f"Missing publication title for {doi_for_paper(paper)}")
    english_title = title[2]
    paper = re.sub(r' data-alternate-title="[^"]+"', f' data-alternate-title="{escape(unescape(english_title))}"', paper, count=1)
    paper = paper.replace(title[0], f'{title[1]}{escape(record["title"])}{title[3]}\n<p class="original-title" lang="en">{english_title}</p>', 1)
    paper, frames = FRAMES.subn(lambda figure: translate_figure(figure, record, english_title), paper)
    if frames != 2:
        raise ValueError(f"Expected two figure views for {doi_for_paper(paper)}, found {frames}")
    paper = re.sub(r'(</i> · )([^<·]+)( · )([^<]+)(</p>)',
                   lambda meta: f'{meta[1]}{translate_date(meta[2])}{meta[3]}{translated_label(meta[4])}{meta[5]}', paper, count=1)
    paper = re.sub(r'( title=")([^"]+)', lambda title: title[1] + translated_label(title[2]), paper)
    localized_text = r'(<summary>|<span class="(?:topic|role) [^>]+>|<a [^>]+>)([^<]+)'
    paper = re.sub(localized_text, lambda element: element[1] + translated_label(element[2]), paper)
    return paper.replace('aria-label="Song Xue’s authorship"', 'aria-label="薛嵩的署名角色"')


def translate_page(english, records):
    chinese = english
    for original, localized in UI.items():
        if original not in chinese:
            raise ValueError(f"Missing English UI source text: {original}")
        chinese = chinese.replace(original, localized, 1)
    chinese = re.sub(r'((?:<label>|<option value="[^"]*">))([^<]+)',
                     lambda entry: entry[1] + translated_label(entry[2]), chinese)
    chinese = re.sub(r'(<h2 id="topic-[^"]+">)([^<]+)',
                     lambda heading: heading[1] + escape(RESEARCH_TOPICS[unescape(heading[2])]), chinese)
    chinese = re.sub(r'(\d{4}) · (\d+)(?=")', r'\1 年 · \2 篇', chinese)
    chinese = re.sub(r'(\d{4}): (\d+)(?=[,"])', r'\1 年：\2 篇', chinese)
    chinese = re.sub(r'(id="count" role="status">)(\d+) publications', r'\1共 \2 篇成果', chinese)
    chinese = PAPERS.sub(lambda paper: translate_paper(paper[0], records[doi_for_paper(paper[0])]), chinese)
    chinese = re.sub(r'(?<=["=])figures/', '../figures/', chinese)
    return chinese


def main():
    english_path = SITE / 'index.html'
    english = english_path.read_text(encoding='utf-8')
    path = Path(__file__).with_name('publications.zh-CN.json')
    records = json.loads(path.read_text(encoding='utf-8'))
    doi_list = [doi_for_paper(match[0]) for match in PAPERS.finditer(english)]
    if not doi_list or len(doi_list) != len(set(doi_list)):
        raise ValueError("Expected distinct DOI keys in the English source")
    missing = set(doi_list) - records.keys()
    extra = records.keys() - set(doi_list)
    if missing or extra:
        raise ValueError(f"Chinese DOI mismatches. Missing: {sorted(missing)}. Extra: {sorted(extra)}.")
    for doi, record in records.items():
        for key in ('title', 'originalAlt', 'aiAlt', 'summary'):
            if not isinstance(record.get(key), str) or not record[key].strip():
                raise ValueError(f"Missing {key} for {doi}")
    english = PAPERS.sub(lambda paper: tag_paper_for_search(paper[0], records[doi_for_paper(paper[0])]), english)
    chinese = translate_page(english, records)
    chinese_path = SITE / 'zh' / 'index.html'
    chinese_path.parent.mkdir(exist_ok=True)
    english_path.write_text(english, encoding='utf-8')
    chinese_path.write_text(chinese, encoding='utf-8')
    print(f"Rendered {len(doi_list)} Chinese publication records.")


if __name__ == '__main__':
    main()
