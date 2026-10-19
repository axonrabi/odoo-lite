# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo.tests import BaseCase
from odoo.tools.rendering_tools import parse_inline_template, render_inline_template

class TestParseInlineTemplate(BaseCase):
    test_tags = {'standard', 'at_install'}

    def test_no_expression(self):
        text = 'a b c'
        self.assertEqual(parse_inline_template(text), [('a b c', '')])

    def test_expression1(self):
        text = 'a {{b}}'
        self.assertEqual(parse_inline_template(text), [('a ', 'b')])

    def test_expression2(self):
        text = 'a {{b}} c'
        self.assertEqual(parse_inline_template(text), [('a ', 'b'), (' c', '')])


class TestRenderInlineTemplate(BaseCase):
    test_tags = {'standard', 'at_install'}

    def test_no_expression(self):
        instructions = [('a b c', '')]
        variables = {}
        self.assertEqual(render_inline_template(instructions, variables), 'a b c')

    def test_expression_evaluates_to_string(self):
        instructions = [('hello ', 'name')]
        variables = {'name': 'world'}
        self.assertEqual(render_inline_template(instructions, variables), 'hello world')

    def test_expression_evaluates_to_truthy_non_string(self):
        instructions = [('count is ', 'count')]
        variables = {'count': 42}
        self.assertEqual(render_inline_template(instructions, variables), 'count is 42')

    def test_expression_evaluates_to_falsy(self):
        instructions = [('value is ', 'val')]

        # Test None
        variables = {'val': None}
        self.assertEqual(render_inline_template(instructions, variables), 'value is ')

        # Test empty string
        variables = {'val': ''}
        self.assertEqual(render_inline_template(instructions, variables), 'value is ')

        # Test False
        variables = {'val': False}
        self.assertEqual(render_inline_template(instructions, variables), 'value is ')

        # Test 0
        variables = {'val': 0}
        self.assertEqual(render_inline_template(instructions, variables), 'value is ')

    def test_multiple_expressions(self):
        instructions = [
            ('hello ', 'name'),
            (', today is ', 'day'),
            ('!', '')
        ]
        variables = {'name': 'Alice', 'day': 'Monday'}
        self.assertEqual(render_inline_template(instructions, variables), 'hello Alice, today is Monday!')
