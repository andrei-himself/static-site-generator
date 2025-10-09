import re, os, shutil

from blocktype import BlockType, block_to_block_type, get_tag_by_type
from htmlnode import HTMLNode, ParentNode, LeafNode
from textnode import TextNode, TextType

def text_node_to_html_node(text_node):
    type = text_node.text_type
    match type:
        case TextType.TEXT:
            return LeafNode(None, text_node.text)
        case TextType.BOLD:
            return LeafNode("b", text_node.text)
        case TextType.ITALIC:
            return LeafNode("i", text_node.text)
        case TextType.CODE:
            return LeafNode("code", text_node.text)
        case TextType.LINK:
            return LeafNode("a", text_node.text, {"href": f"{text_node.url}"})
        case TextType.IMAGE:
            return LeafNode("img", None, {"src": f"{text_node.url}", "alt": f"{text_node.text}"})
        case _:
            raise Exception("Error: invalid TextType")

def split_nodes_delimiter(old_nodes, delimiter, text_type):
    new_nodes = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
        else:    
            splits = node.text.split(delimiter)
            length = len(splits)
            if length == 1:
                new_nodes.append(node)
            elif not length % 2:
                raise Exception("Error: invalid Markdown syntax")
            else:
                for i in range(0, length):
                    if i % 2 == 0 and splits[i] != "":
                        new_nodes.append(TextNode(splits[i], TextType.TEXT))
                    elif i % 2:
                        new_nodes.append(TextNode(splits[i], text_type))
    return new_nodes

def extract_markdown_images(text):
    matches = re.findall(r"!\[([^\[\]]*)\]\(([^\(\)]*)\)", text)
    return matches

def extract_markdown_links(text):
    matches = re.findall(r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)", text)
    return matches

def split_nodes_image(old_nodes):
    new_nodes = []
    for node in old_nodes:
        images = extract_markdown_images(node.text)
        if not len(images):
            new_nodes.append(node)
            continue
        temp = node.text
        for i in range(0, len(images)):
            temp = temp.split(f"![{images[i][0]}]({images[i][1]})", 1)
            if temp[0] != "":
                new_nodes.append(TextNode(temp[0], TextType.TEXT))
            new_nodes.append(TextNode(images[i][0], TextType.IMAGE, images[i][1]))
            temp = temp[1]
        if temp != "":
            new_nodes.append(TextNode(temp, TextType.TEXT))
    return new_nodes

def split_nodes_link(old_nodes):
    new_nodes = []
    for node in old_nodes:
        links = extract_markdown_links(node.text)
        if not len(links):
            new_nodes.append(node)
            continue
        temp = node.text
        for i in range(0, len(links)):
            temp = temp.split(f"[{links[i][0]}]({links[i][1]})", 1)
            if temp[0] != "":
                new_nodes.append(TextNode(temp[0], TextType.TEXT))
            new_nodes.append(TextNode(links[i][0], TextType.LINK, links[i][1]))
            temp = temp[1]
        if temp != "":
            new_nodes.append(TextNode(temp, TextType.TEXT))
    return new_nodes

def text_to_textnodes(text):
    nodes = [TextNode(text, TextType.TEXT)]
    nodes = split_nodes_image(nodes)
    nodes = split_nodes_link(nodes)
    nodes = split_nodes_delimiter(nodes, "**", TextType.BOLD)
    nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
    nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
    return nodes

def markdown_to_blocks(markdown):
    blocks = []
    splits = markdown.split("\n\n")
    for split in splits:
        split = split.strip()
        if split != "":
            blocks.append(split)
    return blocks

def text_to_children(text):
    textnodes = text_to_textnodes(text)
    htmlnodes = []
    for textnode in textnodes:
        htmlnodes.append(text_node_to_html_node(textnode))
    return htmlnodes

def markdown_to_html_node(markdown):
    blocks = markdown_to_blocks(markdown)
    html_nodes = []
    for block in blocks:
        block_type = block_to_block_type(block)
        tag = get_tag_by_type(block, block_type)
        if block_type == BlockType.ULIST or block_type == BlockType.OLIST:
            temp = block.split("\n")
            li_nodes = []
            for line in temp:
                idx = 0
                while line[idx] != " ":
                    idx += 1
                line = line[idx + 1:]
                li_nodes.append(ParentNode("li", text_to_children(line)))
            html_nodes.append(ParentNode(tag, li_nodes))
        elif block_type == BlockType.CODE:
            code = block[4: -3]
            html_nodes.append(ParentNode("pre", [LeafNode("code", code)]))
        elif block_type == BlockType.HEADING:
            idx = 0
            while block[idx] == "#":
                idx += 1
            block = block[idx + 1:]
            html_nodes.append(ParentNode(tag, text_to_children(block)))
        elif block_type == BlockType.QUOTE:
            temp = block.split("\n")
            quote_string = ""
            for line in temp:
                quote_string += line[2:] + " "
            html_nodes.append(ParentNode(tag, text_to_children(quote_string[:-1])))
        elif block_type == BlockType.PARAGRAPH:
            temp = block.split("\n")
            p_string = ""
            for line in temp:
                if line != "":
                    p_string += line + " "
            html_nodes.append(ParentNode(tag, text_to_children(p_string[:-1])))
        else:    
            children = text_to_children(block)
            html_nodes.append(ParentNode(tag, children))
    return ParentNode("div", html_nodes)

def extract_title(markdown):
    splits = markdown.split("\n")

    for split in splits:
        if split[0: 2] == "# ":
            return split[2:]
    raise Exception("Markdown must have a title")

def set_up_docs(docs_path):
    if os.path.exists(docs_path):
        shutil.rmtree(docs_path)
    else:
        os.mkdir(docs_path)

def copy_dir(src, dst):
    entries = os.listdir(src)
    for entry in entries:
        entry_path = os.path.join(src, entry)
        dst_path =os.path.join(dst, entry)
        if os.path.isfile(entry_path):
            shutil.copy(entry_path, dst_path)
            print(f"Copied {entry_path} to {dst_path}.")
        elif os.path.isdir(entry_path):
            os.makedirs(dst_path, exist_ok=True)
            copy_dir(entry_path, dst_path)

def generate_page(from_path, template_path, dest_path, basepath):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")

    with open(from_path) as file:
        markdown = file.read()

    with open(template_path) as file:
        template = file.read()

    html = markdown_to_html_node(markdown).to_html()
    title = extract_title(markdown)
    template = template.replace("{{ Title }}", title)
    template = template.replace("{{ Content }}", html)
    template = template.replace('href="/', f'href="{basepath}')
    template = template.replace('src="/', f'href="{basepath}')

    dest_dir = os.path.dirname(dest_path)
    os.makedirs(dest_dir, exist_ok=True)

    with open(dest_path, "w") as file:
        file.write(template)

def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath):
    os.makedirs(dest_dir_path, exist_ok=True)

    for entry in os.listdir(dir_path_content):
        entry_path = os.path.join(dir_path_content, entry)
        if os.path.isdir(entry_path):
            generate_pages_recursive(entry_path, template_path, os.path.join(dest_dir_path, entry), basepath)
            continue

        # only handle .md files
        if not entry.lower().endswith(".md"):
            continue

        # map foo.md -> foo.html, index.md -> index.html
        name_no_ext = entry[:-3]
        dest_path = os.path.join(dest_dir_path, f"{name_no_ext}.html")
        generate_page(entry_path, template_path, dest_path, basepath)