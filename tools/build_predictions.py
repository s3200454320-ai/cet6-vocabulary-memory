import json
import re
from pathlib import Path

from docx import Document

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
SOURCES = [
    Path(r"E:/xwechat_files/wxid_4pdkigdub1do22_1275/msg/file/2026-12/24预测话题词汇(1)(1).docx"),
    Path(r"E:/xwechat_files/wxid_4pdkigdub1do22_1275/msg/file/2026-12/瑞斯拜考前词汇预测(1).docx"),
]

TOPICS = {
    "环境与能源": """
carbon neutrality|碳中和
global warming|全球变暖
greenhouse emission|温室气体排放
renewable energy|可再生能源
conservation|保护；节约
ecology|生态；生态学
environmentally friendly|环境友好的
climate change|气候变化
sustainable development|可持续发展
environmental protection|环境保护
energy conservation|节约能源
water conservation|水资源保护
green development|绿色发展
solar power|太阳能
carbon dioxide|二氧化碳
environmental awareness|环保意识
environmental legislation|环境立法
""",
    "经济与科技": """
digital economy|数字经济
e-commerce|电子商务
artificial intelligence|人工智能
blockchain technology|区块链技术
Internet of Things|物联网
5G technology|5G技术
economic recovery|经济复苏
inflation|通货膨胀
supply chain|供应链
trade war|贸易战
fiscal policy|财政政策
monetary policy|货币政策
economic reform|经济改革
income distribution|收入分配
employment rate|就业率
cybersecurity|网络安全
driverless car|无人驾驶汽车
technological innovation|技术创新
innovation and entrepreneurship|创新与创业
tariff|关税
levy|征税；税款
workforce|劳动力
employee|雇员
employer|雇主
""",
    "政策与社会发展": """
Belt and Road Initiative|一带一路倡议
rural revitalization strategy|乡村振兴战略
reform and opening-up|改革开放
anti-corruption campaign|反腐倡廉
social welfare|社会福利
social security|社会保障
national unity|民族团结
poverty alleviation|扶贫
Greater Bay Area|大湾区
Hong Kong-Zhuhai-Macau Bridge|港珠澳大桥
urbanization|城市化
remote work|远程工作
public security|公共安全
legal awareness|法律意识
consumer rights|消费者权益
civic responsibility|公民责任
population aging|人口老龄化
work-life balance|工作与生活平衡
""",
    "科研实验": """
experiment|实验
project|项目
program|计划；项目
survey|调查
study|研究
poll|民意调查；投票
aim|目标；旨在
goal|目标
objective|目标；客观的
purpose|目的
intention|意图
target|目标
practice|做法；实践
means|手段
initiative|倡议；举措
measure|措施
method|方法
respondent|受访者
participant|参与者
indicate|表明
demonstrate|证明；展示
illustrate|说明
reveal|揭示
display|显示
""",
    "校园与教育": """
campus|校园
undergraduate|本科生
postgraduate|研究生
bachelor|学士；学士学位
master|硕士；掌握
doctorate|博士学位
curriculum|课程体系；课程大纲
extracurricular|课外的
teacher|教师
tutor|导师
lecturer|讲师
professor|教授
faculty|教职员工
freshman|大一新生
sophomore|大二学生
graduate|毕业生；研究生
homework|家庭作业
assignment|作业；任务
fieldwork|实地考察
online course|在线课程
online education|在线教育
distance learning|远程教育
double-reduction policy|双减政策
cram school|补习学校
internship|实习
seminar|研讨会
diploma|文凭
""",
    "健康医疗": """
virus|病毒
bacteria|细菌
vaccine|疫苗
vaccinate|接种疫苗
quarantine|隔离
pandemic|大流行病
epidemic|流行病
plague|瘟疫
disease|疾病
stroke|中风
heart attack|心脏病发作
hypertension|高血压
diabetes|糖尿病
obesity|肥胖
immune system|免疫系统
telemedicine|远程医疗
public health|公共健康
mental health|心理健康
food safety|食品安全
""",
    "社会问题": """
racial discrimination|种族歧视
gender discrimination|性别歧视
sexism|性别歧视；性别偏见
racism|种族主义
bias|偏见
prejudice|成见；偏见
stereotype|刻板印象
social equality|社会平等
volunteer service|志愿服务
community service|社区服务
financial literacy|财商素养
cultural diversity|文化多样性
cross-cultural communication|跨文化交流
disaster prevention|灾害预防
""",
    "作文题型词": """
submission|投稿；提交
proposal|提案；建议
application|申请；申请书
notice|通知
news report|新闻报道
introduction|介绍；简介
summary|总结
agenda|议程
entrepreneur|企业家
commuting|通勤
utility|公用设施
infrastructure|基础设施
resume|简历
clinic|诊所
""",
}

TOPIC_CONTEXT = {
    "环境与能源": ("作文、阅读", "environmental policy"),
    "经济与科技": ("作文、阅读、听力", "economic and technological development"),
    "政策与社会发展": ("作文、阅读", "social development"),
    "科研实验": ("阅读、听力", "academic research"),
    "校园与教育": ("听力、作文", "education"),
    "健康医疗": ("阅读、听力", "public health"),
    "社会问题": ("作文、阅读", "social issues"),
    "作文题型词": ("作文", "formal writing"),
}


def doc_text(path):
    doc = Document(path)
    return "\n".join(p.text for p in doc.paragraphs).lower()


def normalized(value):
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def present(term, text):
    needle = normalized(term)
    haystack = normalized(text)
    return bool(needle and re.search(rf"(?:^| ){re.escape(needle)}(?: |$)", haystack))


def example_for(term, topic, context):
    if topic == "科研实验" and term in {"indicate", "demonstrate", "illustrate", "reveal", "display"}:
        return f"The results {term} a clear change in public attitudes."
    if topic == "校园与教育" and term in {"teacher", "tutor", "lecturer", "professor", "faculty"}:
        return f"The {term} encouraged students to take part in the discussion."
    if topic == "健康医疗" and term in {"virus", "bacteria", "vaccine", "pandemic", "epidemic"}:
        return f"Public awareness of {term} can improve health protection."
    if topic == "作文题型词" and term in {"proposal", "application", "notice", "summary", "submission"}:
        return f"Please check the requirements before writing the {term}."
    return f"The report highlights the importance of {term} in discussions about {context}."


texts = [doc_text(path) for path in SOURCES]
entries = []
seen = set()
for topic, block in TOPICS.items():
    usage, context = TOPIC_CONTEXT[topic]
    for raw in block.strip().splitlines():
        term, meaning = [part.strip() for part in raw.split("|", 1)]
        key = normalized(term)
        if not key or key in seen:
            continue
        seen.add(key)
        source_hits = [SOURCES[i].stem for i, text in enumerate(texts) if present(term, text)]
        priority = "重点预测" if len(source_hits) == 2 else "补充预测"
        entries.append({
            "term": term,
            "meaning": meaning,
            "topic": topic,
            "usage": usage,
            "priority": priority,
            "sources": source_hits,
            "collocation": f"discuss {term}" if " " not in term else term,
            "example": example_for(term, topic, context),
        })

entries.sort(key=lambda item: (list(TOPICS).index(item["topic"]), item["term"].lower()))
(DIST / "predictions.js").write_text(
    "window.PREDICTION_VOCABULARY = " + json.dumps(entries, ensure_ascii=False, separators=(",", ":")) + ";\n",
    encoding="utf-8",
)

print(json.dumps({
    "entries": len(entries),
    "topics": {topic: sum(item["topic"] == topic for item in entries) for topic in TOPICS},
    "focus": sum(item["priority"] == "重点预测" for item in entries),
    "supplement": sum(item["priority"] == "补充预测" for item in entries),
}, ensure_ascii=False, indent=2))
