# [비활성] Streamlit Pod에서 core/ 모듈 미포함으로 인해 비활성화
# core/category/category_module.py 가 Dockerfile_streamlit에 COPY되지 않아 import 불가
#
# import json
# import streamlit as st
# import streamlit.components.v1 as components
# from chroma.config.constants import CATEGORY_TEMPLATE_PATH
# from core.category.category_module import get_all_category
# # ==============================================
#
#
#
#
# # ==============================================
# # 
# # ==============================================
# @st.cache_data(ttl=100)
#
# def _get_category_html() -> str:
#     template = CATEGORY_TEMPLATE_PATH.read_text(encoding="utf-8")
#     category_data = get_all_category()
#     data_json = json.dumps(category_data, ensure_ascii=False)
#     
#     return template.replace("__CATEGORY_DATA__", data_json)
# # ==============================================
#
#
#
#
# # ==============================================
# # 
# # ==============================================
# def category_view_tab():
#     html_content = _get_category_html()
#     components.html(html_content, height=850, scrolling=False)
# # ==============================================

def category_view_tab():
    pass
