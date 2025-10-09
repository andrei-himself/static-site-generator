from enum import Enum

class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    ULIST = "unordered_list"
    OLIST = "ordered_list"

def block_to_block_type(block):
    lines = block.split("\n")

    if block.startswith(("# ", "## ", "### ", "#### ", "##### ", "###### ")):
        return BlockType.HEADING

    if len(lines) > 1 and lines[0].startswith("```") and lines[-1].startswith("```"):
        return BlockType.CODE

    if block.startswith(">"):
        for line in lines:
            if not line.startswith(">"):
                return BlockType.PARAGRAPH
        return BlockType.QUOTE

    if block.startswith("- "):
        for line in lines:
            if not line.startswith("- "):
                return BlockType.PARAGRAPH
        return BlockType.ULIST

    if block.startswith("1. "):
        i = 1
        for line in lines:
            if not line.startswith(f"{i}. "):
                return BlockType.PARAGRAPH
            i += 1
        return BlockType.OLIST

    return BlockType.PARAGRAPH

def get_tag_by_type(block, block_type):
    match block_type:
        case BlockType.PARAGRAPH:
            return "p"
        case BlockType.HEADING:
            if block.startswith("# "):
                return "h1"
            elif block.startswith("## "):
                return "h2"
            elif block.startswith("### "):
                return "h3"
            elif block.startswith("#### "):
                return "h4"
            elif block.startswith("##### "):
                return "h5"
            elif block.startswith("###### "):
                return "h6"
        case BlockType.QUOTE:
            return "blockquote"
        case BlockType.CODE:
            return "code"
        case BlockType.ULIST:
            return "ul"
        case BlockType.OLIST:
            return "ol"
        case _:
            raise Exception("Error: invalid BlockType")