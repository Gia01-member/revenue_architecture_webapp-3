from flask import Flask, render_template, request

app = Flask(__name__)


def safe_div(numerator, denominator):
    return numerator / denominator if denominator else 0


def parse_int(form, key, default=0):
    try:
        return int(form.get(key, default) or default)
    except (ValueError, TypeError):
        return default


def generate_comment(bottleneck_key, metrics):
    comment_map = {
        "lead_cvr": {
            "title": "集客導線の改善が必要です",
            "body": "Lead CVRが最も低いため、認知からリード化までの導線に課題があります。SEO、SNS、名刺配布、FL配布、訪問ZIN数、交流数など、上流の接触施策を見直すことで母数改善が期待できます。",
            "next_action": "次のアクション：SEO、SNS、配布施策、訪問導線を整理し、Trafficに対するLead獲得率を優先改善してください。",
        },
        "mql_rate": {
            "title": "ナーチャリング設計の見直しが必要です",
            "body": "MQL Rateが最も低いため、リード獲得後の教育・興味形成に課題があります。ホワイトペーパー、イベント、体験会、コミュニティー、メールマガジンなどの導線設計を強化すると改善しやすいです。",
            "next_action": "次のアクション：DL顧客リスト、CX顧客リスト、ロイヤルリスト、LTVリストの導線を整理し、見込み顧客化率を高めてください。",
        },
        "sql_rate": {
            "title": "商談化施策の改善が必要です",
            "body": "SQL Rateが最も低いため、見込み顧客を商談可能状態へ移行する過程に課題があります。訪問、コール、チラシ、展示会、勉強会、コミュニティーなどの接触施策を見直すと改善余地があります。",
            "next_action": "次のアクション：リサーチリスト、訪問リスト、CXリストの運用を見直し、接触頻度と信頼形成を強化してください。",
        },
        "close_rate": {
            "title": "成約導線の改善が必要です",
            "body": "Close Rateが最も低いため、案件化後のクロージングや意思決定支援に課題があります。体験会、感謝祭、勉強会、比較材料、クロージング導線の設計を強化すると改善しやすいです。",
            "next_action": "次のアクション：体験設計、比較支援、提案導線を見直し、OpportunityからCustomerへの転換率を高めてください。",
        },
    }

    default_comment = {
        "title": "全体構造の再確認が必要です",
        "body": "主要なフェーズ率は確認できていますが、率だけでなく母数も合わせて見直すことが重要です。",
        "next_action": "次のアクション：Traffic、Lead、MQL、SQL、Opportunity、Customerのつながりを見ながら、率と母数の両面で改善点を整理してください。",
    }

    base_comment = comment_map.get(bottleneck_key, default_comment)

    summary = (
        f"現在のFinal CVRは {metrics['final_cvr'] * 100:.2f}%、"
        f"CACは ¥{metrics['cac']:,.0f}、"
        f"LTV/CACは {metrics['ltv_cac']:.2f}x、"
        f"ROASは {metrics['roas'] * 100:.1f}%、"
        f"ROIは {metrics['roi'] * 100:.1f}% です。"
        " ボトルネック改善と収益性改善をセットで見ることが重要です。"
    )

    return {
        "title": base_comment["title"],
        "body": base_comment["body"],
        "next_action": base_comment["next_action"],
        "summary": summary,
    }


@app.route("/", methods=["GET", "POST"])
def index():
    default_inputs = {
        "traffic": 20000,
        "lead": 500,
        "mql": 200,
        "sql": 100,
        "opportunity": 30,
        "customer": 9,
        "unit_price": 50000,
        "ad_cost": 200000,
        "cost": 200000,
        "ltv": 80000,
    }

    if request.method == "POST":
        inputs = {
            "traffic": parse_int(request.form, "traffic", 20000),
            "lead": parse_int(request.form, "lead", 500),
            "mql": parse_int(request.form, "mql", 200),
            "sql": parse_int(request.form, "sql", 100),
            "opportunity": parse_int(request.form, "opportunity", 30),
            "customer": parse_int(request.form, "customer", 9),
            "unit_price": parse_int(request.form, "unit_price", 50000),
            "ad_cost": parse_int(request.form, "ad_cost", 200000),
            "cost": parse_int(request.form, "cost", 200000),
            "ltv": parse_int(request.form, "ltv", 80000),
        }
    else:
        inputs = default_inputs.copy()

    traffic = inputs["traffic"]
    lead = inputs["lead"]
    mql = inputs["mql"]
    sql = inputs["sql"]
    opportunity = inputs["opportunity"]
    customer = inputs["customer"]
    unit_price = inputs["unit_price"]
    ad_cost = inputs["ad_cost"]
    cost = inputs["cost"]
    ltv = inputs["ltv"]

    lead_cvr = safe_div(lead, traffic)
    mql_rate = safe_div(mql, lead)
    sql_rate = safe_div(sql, mql)
    close_rate = safe_div(customer, opportunity)
    final_cvr = safe_div(customer, traffic)

    revenue = customer * unit_price
    cac = safe_div(ad_cost, customer)
    ltv_cac = safe_div(ltv, cac)
    roas = safe_div(revenue, ad_cost)
    roi = safe_div((revenue - cost), cost)

    stage_rates = {
        "lead_cvr": lead_cvr,
        "mql_rate": mql_rate,
        "sql_rate": sql_rate,
        "close_rate": close_rate,
    }

    bottleneck_key = min(stage_rates, key=stage_rates.get)
    bottleneck_value = stage_rates[bottleneck_key]

    label_map = {
        "lead_cvr": "Lead CVR",
        "mql_rate": "MQL Rate",
        "sql_rate": "SQL Rate",
        "close_rate": "Close Rate",
    }

    bottleneck_label = label_map[bottleneck_key]

    metrics = {
        "lead_cvr": lead_cvr,
        "mql_rate": mql_rate,
        "sql_rate": sql_rate,
        "close_rate": close_rate,
        "final_cvr": final_cvr,
        "revenue": revenue,
        "cac": cac,
        "ltv": ltv,
        "ltv_cac": ltv_cac,
        "roas": roas,
        "roi": roi,
        "bottleneck_key": bottleneck_key,
        "bottleneck_label": bottleneck_label,
        "bottleneck_value": bottleneck_value,
    }

    metrics["ai_comment"] = generate_comment(bottleneck_key, metrics)

    return render_template(
        "index.html",
        inputs=inputs,
        metrics=metrics,
    )


if __name__ == "__main__":
    app.run(debug=True)
