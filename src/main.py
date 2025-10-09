from functions import generate_pages_recursive, set_up_public, copy_dir

def main():
    public_path = "public"
    static_path = "static"
    set_up_public(public_path)
    copy_dir(static_path, public_path)

    dir_path_content = "content"
    template_path = "template.html"
    dest_path = "public"

    generate_pages_recursive(dir_path_content, template_path, dest_path)

if __name__ == "__main__":
    main()