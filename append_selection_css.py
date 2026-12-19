import os

css_append = """
/* ============================================================
   GLOBAL TEXT SELECTION PREVENTION
   ============================================================ */
body {
    -webkit-user-select: none; /* Safari */
    -moz-user-select: none;    /* Firefox */
    -ms-user-select: none;     /* IE 10 and IE 11 */
    user-select: none;         /* Standard */
}

/* Allow selection in input fields and textareas so users can still type/edit normally */
input, textarea {
    -webkit-user-select: text;
    -moz-user-select: text;
    -ms-user-select: text;
    user-select: text;
}
"""

with open('css/style.css', 'a', encoding='utf-8') as f:
    f.write(css_append)

print("CSS appended to style.css to prevent global text selection.")
