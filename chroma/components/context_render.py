import streamlit.components.v1 as components
# ==============================================




# ==============================================
# 
# ==============================================
def force_scroll_to_top():
    scroll_to_top_js = """
        <script>
            var mainContainers = window.parent.document.querySelectorAll('section[data-testid="stMain"], .main');
            mainContainers.forEach(function(container) {
                container.scrollTop = 0;
            });
        </script>
    """
    components.html(scroll_to_top_js, height=0)
# ==============================================

