import ast
import inspect
import textwrap
from ast import Call, AST
from typing import Any

POLARIS_ALIAS = "pol"
POLARIS_NAMESPACE = "polaris"

class PolarisAttributeInjector(ast.NodeTransformer):
    def __init__(self, attribute_value):
        self.attribute_value = attribute_value

    @staticmethod
    def check_attribute_call(node: Call) -> Any:
        return isinstance(node.func, ast.Attribute)

    def get_attribute(self, node):
        return ast.Attribute(value=node, attr=self.attribute_value, ctx=ast.Load())

class ColAttributeInjector(PolarisAttributeInjector):
    def __init__(self):
        super().__init__(POLARIS_NAMESPACE)

    def visit_Call(self, node: Call) -> Any:
        self.generic_visit(node)
        if (ColAttributeInjector.check_attribute_call(node) and
                isinstance(node.func.value, ast.Name) and
                node.func.value.id == POLARIS_ALIAS and node.func.attr == 'col'):
            return self.get_attribute(node)
        return node


col_attribute_injector = ColAttributeInjector()

def parse_dsl(func):
  target = inspect.unwrap(func)
  source = textwrap.dedent(inspect.getsource(target))
  tree = ast.parse(source)
  func_def = tree.body[0]
  if isinstance(func_def, (ast.FunctionDef, ast.AsyncFunctionDef)):
    func_def.decorator_list = []
  tree = col_attribute_injector.visit(tree)
  ast.fix_missing_locations(tree)

  # 3. Compile and define the function in `namespace`
  code_obj = compile(tree, filename=inspect.getfile(target), mode='exec')
  namespace = dict(target.__globals__)
  exec(code_obj, namespace)

  return namespace[target.__name__]
