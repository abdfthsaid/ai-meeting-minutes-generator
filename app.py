"""Streamlit UI for the AI Meeting Minutes Generator."""

import os
import sys

import streamlit as st
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from minutes_generator import LLMError, ValidationError, generate_minutes
from prompts import SUPPORTED_LANGUAGES

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

UI_TEXT = {
    "English": {
        "title": "AI Meeting Minutes Generator",
        "subtitle": "Paste your meeting notes or transcript and get structured, factual minutes.",
        "language_label": "Output language",
        "input_label": "Meeting notes / transcript",
        "input_placeholder": "Paste raw meeting notes or a transcript here...",
        "generate_button": "Generate Minutes",
        "spinner": "Generating meeting minutes...",
        "summary_header": "Executive Summary",
        "discussion_header": "Key Discussion Points",
        "decisions_header": "Key Decisions",
        "actions_header": "Action Items",
        "col_task": "Task",
        "col_owner": "Owner",
        "col_deadline": "Deadline",
        "review_header": "Review & Edit",
        "review_help": "You can edit the generated minutes below before exporting.",
        "download_button": "Download minutes (.md)",
        "no_items": "None identified.",
        "error_prefix": "Error",
    },
    "Arabic": {
        "title": "مولد محاضر الاجتماعات بالذكاء الاصطناعي",
        "subtitle": "الصق ملاحظات الاجتماع أو النص الكامل للحصول على محضر منظم ودقيق.",
        "language_label": "لغة الإخراج",
        "input_label": "ملاحظات الاجتماع / النص",
        "input_placeholder": "الصق ملاحظات الاجتماع أو النص هنا...",
        "generate_button": "إنشاء المحضر",
        "spinner": "جارٍ إنشاء محضر الاجتماع...",
        "summary_header": "الملخص التنفيذي",
        "discussion_header": "أهم نقاط النقاش",
        "decisions_header": "القرارات الرئيسية",
        "actions_header": "بنود العمل",
        "col_task": "المهمة",
        "col_owner": "المسؤول",
        "col_deadline": "الموعد النهائي",
        "review_header": "المراجعة والتعديل",
        "review_help": "يمكنك تعديل المحضر الناتج أدناه قبل التصدير.",
        "download_button": "تنزيل المحضر (.md)",
        "no_items": "لم يتم تحديد أي عناصر.",
        "error_prefix": "خطأ",
    },
    "Somali": {
        "title": "Abuuraha Qoraal-hoosaadka Kulanka ee AI-ga",
        "subtitle": "Ku dheji qoraalka fiiqan ee kulanka si aad u hesho qoraal-hoosaad qaab leh oo run ah.",
        "language_label": "Luqadda wax-soo-saanka",
        "input_label": "Qoraalka kulanka / Duubista qoraalka",
        "input_placeholder": "Halkan ku dheji qoraalka kulanka ama duubista...",
        "generate_button": "Samee Qoraal-hoosaadka",
        "spinner": "Waa la samaynayaa qoraal-hoosaadka kulanka...",
        "summary_header": "Kooban Fulinta",
        "discussion_header": "Dhibcaha Muhiimka ah ee Doodda",
        "decisions_header": "Go'aannada Muhiimka ah",
        "actions_header": "Waxyaabaha La Qabanayo",
        "col_task": "Hawsha",
        "col_owner": "Mas'uulka",
        "col_deadline": "Taariikhda Dhammaadka",
        "review_header": "Dib u Eegis & Wax Ka Beddelid",
        "review_help": "Waxaad wax ka beddeli kartaa qoraal-hoosaadka hoose ka hor inta aadan dhoofin.",
        "download_button": "Soo Deji Qoraal-hoosaadka (.md)",
        "no_items": "Wax lama helin.",
        "error_prefix": "Khalad",
    },
}


def format_as_markdown(result: dict, text: dict) -> str:
    lines = [f"# {text['title']}\n"]
    lines.append(f"## {text['summary_header']}\n\n{result['summary']}\n")

    lines.append(f"## {text['discussion_header']}\n")
    if result["discussion_points"]:
        lines += [f"- {p}" for p in result["discussion_points"]]
    else:
        lines.append(text["no_items"])
    lines.append("")

    lines.append(f"## {text['decisions_header']}\n")
    if result["decisions"]:
        lines += [f"- {d}" for d in result["decisions"]]
    else:
        lines.append(text["no_items"])
    lines.append("")

    lines.append(f"## {text['actions_header']}\n")
    if result["action_items"]:
        lines.append(f"| {text['col_task']} | {text['col_owner']} | {text['col_deadline']} |")
        lines.append("|---|---|---|")
        for item in result["action_items"]:
            lines.append(f"| {item['task']} | {item['owner']} | {item['deadline']} |")
    else:
        lines.append(text["no_items"])

    return "\n".join(lines)


def main() -> None:
    st.set_page_config(page_title="AI Meeting Minutes Generator", page_icon="📝", layout="centered")

    if "language" not in st.session_state:
        st.session_state.language = "English"

    language = st.sidebar.selectbox(
        "Language / اللغة / Luqadda",
        list(SUPPORTED_LANGUAGES.keys()),
        index=list(SUPPORTED_LANGUAGES.keys()).index(st.session_state.language),
    )
    st.session_state.language = language
    text = UI_TEXT[language]
    is_rtl = language == "Arabic"

    if is_rtl:
        st.markdown(
            "<style>.stTextArea textarea, .stMarkdown, .stDataFrame { direction: rtl; text-align: right; }</style>",
            unsafe_allow_html=True,
        )

    st.title(text["title"])
    st.caption(text["subtitle"])

    notes = st.text_area(text["input_label"], height=280, placeholder=text["input_placeholder"])

    if st.button(text["generate_button"], type="primary"):
        try:
            with st.spinner(text["spinner"]):
                result = generate_minutes(notes, language=language)
            st.session_state.result = result
            st.session_state.result_language = language
        except ValidationError as exc:
            st.warning(str(exc))
            st.session_state.pop("result", None)
        except LLMError as exc:
            st.error(f"{text['error_prefix']}: {exc}")
            st.session_state.pop("result", None)

    if "result" in st.session_state:
        result = st.session_state.result
        st.divider()

        st.subheader(text["summary_header"])
        st.write(result["summary"] or text["no_items"])

        st.subheader(text["discussion_header"])
        if result["discussion_points"]:
            for point in result["discussion_points"]:
                st.markdown(f"- {point}")
        else:
            st.write(text["no_items"])

        st.subheader(text["decisions_header"])
        if result["decisions"]:
            for decision in result["decisions"]:
                st.markdown(f"- {decision}")
        else:
            st.write(text["no_items"])

        st.subheader(text["actions_header"])
        if result["action_items"]:
            st.table(
                [
                    {
                        text["col_task"]: item["task"],
                        text["col_owner"]: item["owner"],
                        text["col_deadline"]: item["deadline"],
                    }
                    for item in result["action_items"]
                ]
            )
        else:
            st.write(text["no_items"])

        st.divider()
        st.subheader(text["review_header"])
        st.caption(text["review_help"])
        markdown_output = format_as_markdown(result, text)
        edited = st.text_area("Markdown", value=markdown_output, height=300, label_visibility="collapsed")

        st.download_button(
            text["download_button"],
            data=edited,
            file_name="meeting_minutes.md",
            mime="text/markdown",
        )


if __name__ == "__main__":
    main()
