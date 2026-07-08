from compiler.ast import nodes


class NodeVisitor:
    def visit(self, node: nodes.Node):
        method_name = f"visit_{type(node).__name__}"
        method = getattr(self, method_name, self.generic_visit)
        return method(node)

    def generic_visit(self, node: nodes.Node):
        raise NotImplementedError(f"No visitor method for {type(node).__name__}")

