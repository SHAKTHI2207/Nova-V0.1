from __future__ import annotations

from compiler.ast import nodes


def print_ast(node: nodes.Node) -> str:
    lines = [_label(node)]
    children = _children(node)

    for index, child in enumerate(children):
        is_last = index == len(children) - 1
        _append_child(lines, child, "", is_last)

    return "\n".join(lines)


def _append_child(lines: list[str], child: nodes.Node, prefix: str, is_last: bool) -> None:
    connector = "`-- " if is_last else "|-- "
    lines.append(f"{prefix}{connector}{_label(child)}")

    child_prefix = f"{prefix}{'    ' if is_last else '|   '}"
    children = _children(child)

    for index, grandchild in enumerate(children):
        _append_child(lines, grandchild, child_prefix, index == len(children) - 1)


def _label(node: nodes.Node) -> str:
    if isinstance(node, nodes.AssignmentNode):
        return f"AssignmentNode({node.name})"
    if isinstance(node, nodes.ImportNode):
        return f'ImportNode("{node.target}")' if node.is_path else f"ImportNode({node.target})"
    if isinstance(node, nodes.FunctionNode):
        return f"FunctionNode({node.name})"
    if isinstance(node, nodes.Identifier):
        return f'Identifier("{node.name}")'
    if isinstance(node, nodes.NumberLiteral):
        return f"NumberLiteral({node.value})"
    if isinstance(node, nodes.StringLiteral):
        return f'StringLiteral("{node.value}")'
    if isinstance(node, nodes.BooleanLiteral):
        return f"BooleanLiteral({str(node.value).lower()})"
    if isinstance(node, nodes.BinaryExpression):
        return f'BinaryExpression("{node.operator.lexeme}")'
    if isinstance(node, nodes.UnaryExpression):
        return f'UnaryExpression("{node.operator.lexeme}")'
    if isinstance(node, nodes.CallExpression):
        return "CallExpression"
    return type(node).__name__


def _children(node: nodes.Node) -> list[nodes.Node]:
    if isinstance(node, nodes.ProgramNode):
        return list(node.statements)
    if isinstance(node, nodes.PrintNode):
        return [node.expression]
    if isinstance(node, nodes.AssignmentNode):
        return [node.value]
    if isinstance(node, nodes.IfNode):
        children: list[nodes.Node] = [node.condition, *node.then_body, *node.orelse_branches]
        if node.else_body is not None:
            children.extend(node.else_body)
        return children
    if isinstance(node, nodes.OrelseBranch):
        return [node.condition, *node.body]
    if isinstance(node, nodes.RepeatNode):
        return [node.count, *node.body]
    if isinstance(node, nodes.FunctionNode):
        return list(node.body)
    if isinstance(node, nodes.ReturnNode):
        return [] if node.value is None else [node.value]
    if isinstance(node, nodes.ExpressionStatementNode):
        return [node.expression]
    if isinstance(node, nodes.BinaryExpression):
        return [node.left, node.right]
    if isinstance(node, nodes.UnaryExpression):
        return [node.operand]
    if isinstance(node, nodes.CallExpression):
        return [node.callee, *node.arguments]
    return []

