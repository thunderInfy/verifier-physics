# Docstrings from doc/tools/generate_callgraph.py (Python; signature line and docstring only, code bodies not shown)

[docstring: doc.tools.generate_callgraph (doc/tools/generate_callgraph.py, line 1)]
signature: module doc.tools.generate_callgraph

code_saturne Call Graph Generator
=================================

Generates an interactive, standalone HTML call graph and Graphviz DOT/SVG/Mermaid
architectural representations of the main code_saturne solver execution stages:
  1. Setup
  2. Mesh Preprocessing
  3. Initialization
  4. Time Loop (Navier-Stokes, Turbulence, Radiation, Scalars, Lagrangian, etc.)
  5. Finalization

Identifies major solver milestones (iterative solves, velocity prediction,
pressure correction, mass flux updates, Lagrangian steps, couplings) and all
user-defined function call sites (cs_user_*), clearly indicating whether each
function is called:
  - Once only [1x]
  - Once per time step [1x / Step]
  - Multiple times per time step [Nx / Step]

Outputs:
  - Standalone Interactive HTML with settable detail levels (Summary vs Detailed),
    zoom/pan, search, filter by frequency, and inspector sidebar.
  - Graphviz DOT files (summary and detailed).
  - Markdown with Mermaid diagram syntax.

[docstring: doc.tools.generate_callgraph.CallNode (doc/tools/generate_callgraph.py, line 93)]
signature: class CallNode:

Represents a node in the code_saturne execution call graph.

[docstring: doc.tools.generate_callgraph.build_saturne_call_graph (doc/tools/generate_callgraph.py, line 147)]
signature: def build_saturne_call_graph() -> Dict[str, CallNode]:

Constructs the comprehensive data model of code_saturne operations.

[docstring: doc.tools.generate_callgraph.generate_interactive_html (doc/tools/generate_callgraph.py, line 1227)]
signature: def generate_interactive_html(nodes: Dict[str, CallNode], output_path: str):

Generates a rich, self-contained interactive HTML visualization.

[docstring: doc.tools.generate_callgraph.generate_graphviz_dot (doc/tools/generate_callgraph.py, line 2081)]
signature: def generate_graphviz_dot(nodes: Dict[str, CallNode], output_path: str, detail_level: DetailLevel=DetailLevel.BOTH):

Generates a structured Graphviz DOT file with calling-order aligned ranks.

[docstring: doc.tools.generate_callgraph.generate_standalone_svg (doc/tools/generate_callgraph.py, line 2283)]
signature: def generate_standalone_svg(nodes: Dict[str, CallNode], output_path: str, detail_level: DetailLevel=DetailLevel.SUMMARY):

Generates a portrait-oriented standalone SVG with left and right columns
strictly aligned according to the actual calling sequence.

[docstring: doc.tools.generate_callgraph.render_svg_node (doc/tools/generate_callgraph.py, line 2585)]
signature: def render_svg_node(node: CallNode, x: int, y: int, w: int, h: int) -> str:

Renders a single node card in SVG.

[docstring: doc.tools.generate_callgraph.generate_markdown_mermaid (doc/tools/generate_callgraph.py, line 2639)]
signature: def generate_markdown_mermaid(nodes: Dict[str, CallNode], output_path: str):

Generates documentation in Markdown format with structured Mermaid diagrams.
