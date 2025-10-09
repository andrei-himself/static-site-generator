import unittest

from htmlnode import HTMLNode, LeafNode, ParentNode

class TestHTMLNode(unittest.TestCase):
    def test_propstohtml(self):
        node = HTMLNode("h1", "Heading 1 value", ["child1", "child2"], {"prop1": "prop1 value"})
        node2 = HTMLNode("a", "Anchor value", props = {"href": "boot.dev"})
        self.assertEqual(node.props_to_html(), ' prop1="prop1 value"')
        self.assertEqual(node2.props_to_html(), ' href="boot.dev"')

    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!")
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")
        node1 = LeafNode("a", "anchor text", {"href": "boot.dev"})
        self.assertEqual(node1.to_html(), '<a href="boot.dev">anchor text</a>')

    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_to_html_basic(self):
        node = ParentNode(
            "p",
            [
                LeafNode("b", "Bold text"),
                LeafNode(None, "Normal text"),
                LeafNode("i", "italic text"),
                LeafNode(None, "Normal text"),
            ],
        )
        self.assertEqual(node.to_html(), "<p><b>Bold text</b>Normal text<i>italic text</i>Normal text</p>")

    def test_to_html_nested_with_props(self):
        child = LeafNode("b", "Bold anchor text")
        node = ParentNode(
            "p",
            [
                LeafNode("b", "Bold text"),
                LeafNode(None, "Normal text"),
                ParentNode("a", [child], {"href": "boot.dev"}),
                LeafNode(None, "Normal text"),
            ],
        )
        self.assertEqual(node.to_html(), '<p><b>Bold text</b>Normal text<a href="boot.dev"><b>Bold anchor text</b></a>Normal text</p>')

    def test_to_html_with_multiple_children(self):
        grandchild_node1 = LeafNode("p", "grandchild1")
        grandchild_node2 = LeafNode("b", "grandchild2")
        grandchild_node3 = LeafNode("i", "grandchild3")
        child_node = ParentNode("span", [grandchild_node1, grandchild_node2, grandchild_node3])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><p>grandchild1</p><b>grandchild2</b><i>grandchild3</i></span></div>",
        )

if __name__ == "__main__":
    unittest.main()