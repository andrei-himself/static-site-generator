import sys
from functions import generate_pages_recursive, set_up_docs, copy_dir

def main():
    docs_path = "docs"
    static_path = "static"
    set_up_docs(docs_path)
    copy_dir(static_path, docs_path)

    dir_path_content = "content"
    template_path = "template.html"
    dest_path = "docs"

    arguments = sys.argv
    basepath = arguments[1] if len(arguments) > 1 else "/"

    generate_pages_recursive(dir_path_content, template_path, dest_path, basepath)

if __name__ == "__main__":
    main()