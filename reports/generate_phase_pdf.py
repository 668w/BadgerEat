from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "badgereat_phase_report.pdf"
FONT_PATH = Path("/System/Library/Fonts/Supplemental/Arial Unicode.ttf")

pdfmetrics.registerFont(TTFont("ArialUnicode", str(FONT_PATH)))

styles = getSampleStyleSheet()

title_style = ParagraphStyle(
    "TitleCN",
    parent=styles["Title"],
    fontName="ArialUnicode",
    fontSize=24,
    leading=31,
    textColor=colors.HexColor("#b00020"),
    alignment=TA_LEFT,
    spaceAfter=6,
)

meta_style = ParagraphStyle(
    "MetaCN",
    parent=styles["Normal"],
    fontName="ArialUnicode",
    fontSize=9.5,
    leading=14,
    textColor=colors.HexColor("#555555"),
    spaceAfter=15,
)

heading_style = ParagraphStyle(
    "HeadingCN",
    parent=styles["Heading2"],
    fontName="ArialUnicode",
    fontSize=14.5,
    leading=20,
    textColor=colors.HexColor("#111111"),
    spaceBefore=12,
    spaceAfter=6,
)

body_style = ParagraphStyle(
    "BodyCN",
    parent=styles["BodyText"],
    fontName="ArialUnicode",
    fontSize=10.3,
    leading=16,
    spaceAfter=7,
)

small_style = ParagraphStyle(
    "SmallCN",
    parent=body_style,
    fontSize=8.8,
    leading=13,
    textColor=colors.HexColor("#555555"),
)

code_style = ParagraphStyle(
    "CodeCN",
    parent=body_style,
    fontName="Courier",
    fontSize=8.8,
    leading=12,
    backColor=colors.HexColor("#f2f2f2"),
    borderPadding=5,
    leftIndent=8,
    rightIndent=8,
)


def p(text, style=body_style):
    return Paragraph(text, style)


def bullets(items):
    return ListFlowable(
        [ListItem(p(item), leftIndent=12) for item in items],
        bulletType="bullet",
        start="circle",
        leftIndent=16,
        bulletFontName="ArialUnicode",
        bulletFontSize=8,
    )


def table(data, widths):
    converted = [[p(cell, body_style) for cell in row] for row in data]
    t = Table(converted, colWidths=widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), "ArialUnicode"),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eeeeee")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#111111")),
                ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#cccccc")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return t


doc = SimpleDocTemplate(
    str(OUT),
    pagesize=letter,
    rightMargin=0.65 * inch,
    leftMargin=0.65 * inch,
    topMargin=0.62 * inch,
    bottomMargin=0.62 * inch,
)

story = []
story.append(p("BadgerEat 项目阶段汇报", title_style))
story.append(p("作者：Jolin Wang　｜　阶段：本地可运行原型与推荐系统集成　｜　日期：2026-06-17", meta_style))
story.append(
    p(
        "<b>阶段结论：</b>BadgerEat 已完成从 Yelp 餐厅数据清洗、模型特征构建、概率推荐算法、FastAPI 后端接口，到 React 前端搜索页面和地图展示的端到端原型。当前系统已经可以在本地通过前端表单提交用户偏好，调用后端 <b>/api/recommend</b>，并返回餐厅推荐结果。"
    )
)

story.append(p("1. 项目目标", heading_style))
story.append(
    p(
        "BadgerEat 是一个面向学生用餐场景的餐厅推荐系统。项目核心目标是根据用户输入的菜系、预算、距离、出餐速度、评分和是否需要外带等偏好，为用户推荐更匹配的餐厅，并通过网页界面和地图辅助用户理解推荐结果。"
    )
)

story.append(p("2. 当前完成情况", heading_style))
story.append(
    table(
        [
            ["模块", "完成内容", "当前状态"],
            [
                "数据处理",
                "从 clean_philly_restaurants.csv 读取清洗后的 Yelp 数据，提取 cuisine、price_level、takeout、fast_food_score、distance_miles 等模型字段。",
                "已完成，可通过 backend/run_philly_model.py 重新生成 backend/data/restaurants.csv。",
            ],
            [
                "推荐模型",
                "实现 cuisine、budget、distance、speed、rating、takeout 等评分函数，并使用权重加权与 softmax 生成概率排序。",
                "已完成基础版本，可返回 Top-N 推荐。",
            ],
            [
                "后端 API",
                "使用 FastAPI 实现 POST /api/recommend，接收用户偏好 JSON，返回推荐餐厅列表。",
                "已完成，本地运行端口为 localhost:8000。",
            ],
            [
                "前端页面",
                "使用 React + Vite 构建搜索页面，包含偏好输入、权重滑块、外带选项、结果列表和错误提示。",
                "已完成本地原型，本地运行端口为 localhost:5173。",
            ],
            [
                "地图展示",
                "使用 Leaflet / React-Leaflet 显示地图、餐厅 Marker 和 Re-center 按钮。",
                "已集成，后续需进一步统一数据城市与地图默认中心。",
            ],
        ],
        [0.92 * inch, 3.15 * inch, 2.05 * inch],
    )
)

story.append(p("3. 数据与特征工程", heading_style))
story.append(
    p(
        "当前模型数据文件为 backend/data/restaurants.csv，由 backend/run_philly_model.py 生成。生成后的数据包含 4,377 条餐厅记录，字段包括："
    )
)
story.append(
    bullets(
        [
            "id、name、address、categories",
            "cuisine、price_level、rating、review_count",
            "distance_miles、latitude、longitude",
            "takeout、fast_food_score、is_open",
        ]
    )
)
story.append(
    p(
        "数据处理脚本已完成关键字段转换：Yelp attributes 字符串解析、价格等级提取、外带可用性提取、菜系关键词归类、快餐/便利程度估计，以及基于校园中心点的 haversine 英里距离计算。"
    )
)

story.append(p("4. 推荐算法设计", heading_style))
story.append(
    p(
        "当前推荐逻辑采用可解释的加权评分模型。每家餐厅会被计算多个子分数："
    )
)
story.append(
    bullets(
        [
            "<b>菜系匹配：</b>精确匹配得分最高，相关菜系组获得部分得分。",
            "<b>预算匹配：</b>价格等级越接近用户预算，得分越高。",
            "<b>距离匹配：</b>在最大距离内越近得分越高，超过最大距离则距离分为 0。",
            "<b>评分可信度：</b>结合星级评分和评论数量，避免只看评分忽略样本量。",
            "<b>速度与外带：</b>根据餐厅类别估计出餐便利性，并根据用户是否选择 takeout 调整。",
        ]
    )
)
story.append(p("最终分数通过用户权重组合，再用 softmax 转换为概率值，便于排序和展示推荐强度。"))

story.append(PageBreak())
story.append(p("5. 前后端集成", heading_style))
story.append(
    p(
        "前端在 frontend/src/pages/Search.jsx 中通过 fetch('/api/recommend') 调用后端。Vite 配置中已将 /api 代理到 http://localhost:8000，因此本地开发时需要同时运行前端和后端。"
    )
)
story.append(p("后端启动命令："))
story.append(p("cd /Users/jolinwang/MYprojs/BadgerEat/backend<br/>.venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000", code_style))
story.append(p("前端启动命令："))
story.append(p("cd /Users/jolinwang/MYprojs/BadgerEat/frontend<br/>npm run dev", code_style))

story.append(p("6. 本阶段验证结果", heading_style))
story.append(
    bullets(
        [
            "已确认后端依赖可导入：FastAPI、Uvicorn、Pandas、NumPy。",
            "已成功运行 run_philly_model.py，并生成 backend/data/restaurants.csv。",
            "数据生成后脚本可打印推荐结果，例如 Japanese、预算 2、2 英里内、支持外带的 Top 10 餐厅。",
            "前端页面已能显示搜索表单、权重滑块、结果区域和 Leaflet 地图。",
        ]
    )
)

story.append(p("7. 已发现的问题与风险", heading_style))
story.append(
    bullets(
        [
            "<b>城市/地图中心不一致：</b>当前数据文件主要来自 Philadelphia 餐厅，但地图默认中心设置在 Madison。后续需要统一为 UW-Madison 数据，或将地图中心切换到 Philadelphia。",
            "<b>模型逻辑重复：</b>main.py 和 recommender_model.py 中存在相似的推荐函数，后续可合并为单一模型模块，避免维护两份逻辑。",
            "<b>输入校验仍较基础：</b>前端和后端对预算、距离、权重范围的校验可以更严格。",
            "<b>推荐解释不足：</b>目前返回结果包含分数和概率，但前端尚未展示“为什么推荐这家”。",
        ]
    )
)

story.append(p("8. 下一阶段计划", heading_style))
story.append(
    bullets(
        [
            "统一数据城市和地图中心，确保推荐结果与地图位置一致。",
            "整理后端代码结构，将推荐逻辑集中到 recommender_model.py，让 main.py 只负责 API。",
            "增加推荐解释字段，例如 cuisine match、distance score、budget score。",
            "完善前端结果卡片，显示地址、距离、评分、价格等级和推荐原因。",
            "加入基础测试：数据生成脚本测试、API 请求测试、推荐结果字段测试。",
            "准备部署方案，例如 Vercel 前端 + Render/Fly.io 后端，或统一 Docker 化。",
        ]
    )
)

story.append(p("9. 阶段总结", heading_style))
story.append(
    p(
        "BadgerEat 当前已经从概念验证推进到可运行的全栈原型阶段。项目的核心链路已经打通：数据处理生成模型表、推荐模型计算餐厅排序、FastAPI 提供接口、React 前端提交用户偏好并展示推荐。下一阶段的重点应从“能跑通”转向“更一致、更可解释、更稳定”，特别是数据城市一致性、后端结构整理和推荐结果展示质量。"
    )
)

story.append(Spacer(1, 10))
story.append(
    p(
        "Generated from current local repository state. Key files: backend/run_philly_model.py, backend/main.py, backend/recommender_model.py, frontend/src/pages/Search.jsx, frontend/src/components/Map.jsx.",
        small_style,
    )
)

doc.build(story)
print(OUT)
