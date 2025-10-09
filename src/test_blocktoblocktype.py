import unittest

from blocktype import BlockType, block_to_block_type

class TestBlockToBlockType(unittest.TestCase):
    def test_heading(self):
        block = "### Heading 3"
        self.assertEqual(block_to_block_type(block), BlockType.HEADING)

    def test_code(self):
        block = "```\ncode block\n```"
        self.assertEqual(block_to_block_type(block), BlockType.CODE)

    def test_quote(self):
        block = ">line1\n> line2\n>"
        self.assertEqual(block_to_block_type(block), BlockType.QUOTE)

    def test_ulist(self):
        block = "- line1\n- line2\n- "
        self.assertEqual(block_to_block_type(block), BlockType.ULIST)

    def test_olist(self):
        block = "1. line1\n2. line2\n3. line3 "
        self.assertEqual(block_to_block_type(block), BlockType.OLIST)
        
    def test_p(self):
        block = "1.line1\n2. line2\n3. "
        self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)