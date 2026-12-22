import pandas as pd
from src.llm import ask
from src.predict import predict


def manager(brief, n):
    return ask("You are the Manager of an AI marketing agency for a bank. Be concise.",
               f"Campaign brief: {brief}\nWe will contact {n} customers. Write a 4-step plan, "
               "one line each, naming these employees: Data Analyst, Data Scientist, "
               "Strategist, Copywriter, Compliance Officer.")


def data_analyst(df):
    facts = {"customers": len(df),
             "average_age": round(df.age.mean(), 1),
             "top_3_jobs": df.job.value_counts().head(3).to_dict(),
             "contact_type": df.contact.value_counts().to_dict(),
             "previously_contacted_percent": round((df.pdays != 999).mean() * 100, 1)}
    text = ask("You are the Data Analyst of a bank marketing agency.",
               f"Facts computed from the customer file: {facts}\n"
               "Write 3 short insights using only these facts.")
    return facts, text


def data_scientist(df, n):
    scored = df.copy()
    scored["probability"] = predict(df)
    top = scored.sort_values("probability", ascending=False).head(n)
    stats = {"average_probability_all": round(scored.probability.mean(), 3),
             "average_probability_selected": round(top.probability.mean(), 3),
             "top_3_jobs": top.job.value_counts().head(3).to_dict(),
             "contact_type": top.contact.value_counts().to_dict(),
             "average_age": round(top.age.mean(), 1)}
    return top, stats


def strategist(brief, stats):
    return ask("You are the Strategist of a bank marketing agency.",
               f"Campaign brief: {brief}\nFacts about the selected customers: {stats}\n"
               "Write a target group description, the best contact channel and a timing "
               "suggestion in 4 short bullet points. Use only these facts.")


FOOTER = ("\n\n---\nStandard disclosure (added automatically): Terms and conditions apply. "
          "Deposits may carry early-withdrawal penalties; see the product sheet for fees. "
          "Capital is not guaranteed beyond the legal deposit protection limit. "
          "To stop receiving marketing messages, reply STOP or use the unsubscribe link. "
          "We process your data according to our privacy notice.")


def copywriter(brief, strategy, feedback=""):
    text = ask("You are the Copywriter of a bank marketing agency.",
               f"Campaign brief: {brief}\nStrategy: {strategy}\n"
               f"Compliance feedback to fix (may be empty): {feedback}\n"
               "Write one short email (subject + body) and a 4-line phone script. "
               "Do not promise guaranteed returns, do not quote any specific interest rate "
               "(write 'see current rates'), do not use pressure or urgency, and do not "
               "mention personal data. A standard legal footer is added automatically, "
               "so do not write one.")
    return text + FOOTER


def compliance_officer(text):
    return ask("You are the Compliance Officer of a bank. You only check for these problems: "
               "(1) guaranteed or false promises, (2) pressure or urgency tactics, "
               "(3) use of sensitive personal data. The standard footer at the end already "
               "covers terms, fees, opt-out and privacy, so do not ask for those again.",
               f"Text to review:\n{text}\n\nReply with exactly 'APPROVED' on the first line "
               "if none of the 3 problems is present, or 'REVISE:' followed by the reasons.")

def run_agency(brief, n, customers):
    log = []
    plan = manager(brief, n)
    log.append(("Manager", plan))
    facts, insights = data_analyst(customers)
    log.append(("Data Analyst", insights))
    top, stats = data_scientist(customers, n)
    log.append(("Data Scientist", f"Selected the {n} customers most likely to subscribe. {stats}"))
    strategy = strategist(brief, stats)
    log.append(("Strategist", strategy))
    feedback, text = "", ""
    for attempt in range(1, 4):
        text = copywriter(brief, strategy, feedback)
        log.append(("Copywriter", text))
        verdict = compliance_officer(text)
        log.append(("Compliance Officer", verdict))
        if verdict.upper().startswith("APPROVED"):
            break
        feedback = verdict
    report = (f"# Campaign report\n\n**Brief:** {brief}\n\n## Plan\n{plan}\n\n"
              f"## Customer insights\n{insights}\n\n## Selected customers\n{stats}\n\n"
              f"## Strategy\n{strategy}\n\n## Approved message\n{text}\n\n"
              f"## Compliance\n{verdict}\n")
    return {"log": log, "selected": top, "report": report, "approved": verdict.upper().startswith("APPROVED")}


if __name__ == "__main__":
    from src.pipeline import ROOT
    data = pd.read_csv(ROOT / "data" / "sample" / "customers_sample.csv")
    result = run_agency("Promote a 12-month term deposit to new customers", 50, data)
    print(result["report"])