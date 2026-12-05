"""Builds the PDF report. Vaibhav Gupta - 2501420009"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table,
                                TableStyle, Image, Preformatted, KeepTogether)
from PIL import Image as PI

NAME, ROLL = "Vaibhav Gupta", "2501420009"
ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=16, textColor=colors.HexColor("#1a3c6e"), spaceBefore=6)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=12, textColor=colors.HexColor("#1a3c6e"))
B = ParagraphStyle("B", parent=ss["BodyText"], fontSize=10, leading=14)
C = ParagraphStyle("C", parent=B, fontSize=8.5, textColor=colors.grey, alignment=1)
code = ParagraphStyle("code", fontName="Courier", fontSize=7.5, leading=9.2, backColor=colors.HexColor("#f3f3f3"), borderPadding=4)

def footer(c, d):
    c.saveState(); c.setFont("Helvetica", 8); c.setFillColor(colors.grey)
    c.drawString(2*cm, 1.2*cm, f"Mini-Courier Planner | {NAME} | Roll No. {ROLL}")
    c.drawRightString(A4[0]-2*cm, 1.2*cm, f"Page {d.page}"); c.restoreState()

def img(path, width=15.5*cm):
    w, h = PI.open(path).size
    return Image(path, width=width, height=width*h/w)

def tbl(data, widths=None, head=True):
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [("GRID", (0,0), (-1,-1), .4, colors.grey), ("FONTSIZE", (0,0), (-1,-1), 8.5),
          ("VALIGN", (0,0), (-1,-1), "TOP")]
    if head: st += [("BACKGROUND", (0,0), (-1,0), colors.HexColor("#dce6f5")), ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold")]
    t.setStyle(TableStyle(st)); return t

def P(t, s=B): return Paragraph(t, s)
def cell(t): return Paragraph(t, ParagraphStyle("c", parent=B, fontSize=8.5, leading=10.5))

O = "outputs/"
out = open(O + "run_output.txt").read().split("\n")
def block(a, b): return Preformatted("\n".join(out[a:b]), code)
def idx(s): return next(i for i, l in enumerate(out) if l.startswith(s))
sp = idx("Dijkstra shortest"); t2 = idx("TEST 2") - 1; pb = idx("PERFORMANCE") - 1

S = []
# ---------- cover
S += [Spacer(1, 3*cm), P("K.R. Mangalam University, Gurugram, Haryana", ParagraphStyle("x", parent=B, alignment=1, fontSize=13)),
      Spacer(1, 1*cm), P("<b>Capstone Assignment</b>", ParagraphStyle("t", parent=ss["Title"], fontSize=26)),
      P("<b>Mini-Courier Planner</b>", ParagraphStyle("t2", parent=ss["Title"], fontSize=20, textColor=colors.HexColor("#1a3c6e"))),
      P("Integrated use of Sorting, Dynamic Programming, Dijkstra and TSP Approximation", ParagraphStyle("s", parent=B, alignment=1)),
      Spacer(1, 1.5*cm),
      tbl([["Student Name", NAME], ["Roll Number", ROLL], ["Course", "Design & Analysis of Algorithms (ETCCDA302)"],
           ["Programme", "B.Tech CSE & Specializations"], ["Faculty", "Dr. Shweta Agarwal"],
           ["Language", "Python 3"], ["Submission", "Zosima (file upload: source ZIP + this report)"]],
          [5*cm, 10*cm], head=False), PageBreak()]

# ---------- contents / summary
S += [P("Overview", H1),
      P("The Mini-Courier Planner takes a list of parcels (destination, weight, priority, deadline) and a road graph of delivery "
        "points, and produces (a) a priority ordering of parcels, (b) the best set of parcels to load for one trip, (c) shortest "
        "paths between delivery points, and (d) an ordered delivery route that starts and ends at the depot. Runtime of each stage "
        "is measured on small and large datasets. All code is original, commented Python, and the project passes its unit tests."),
      tbl([["Phase", "Title", "Where covered"],
           ["1", "Courier Problem Design and Planning", "Section 1, design diagram, data design"],
           ["2", "Package Prioritization and Box Filling", "Section 2, sorting + DP knapsack output"],
           ["3", "Route Maker and Graph Processing", "Section 3, Dijkstra + NN-TSP output, route map"],
           ["4", "Performance Testing and Optimization", "Section 4, charts, tables, optimisation notes"],
           ["5", "Final Report and Demonstration", "Section 5, screenshots, how to run, conclusion"]],
          [1.5*cm, 7*cm, 7.5*cm]), Spacer(1, .4*cm)]

# ---------- phase 1
S += [P("1. Courier Problem Design and Planning (Phase 1)", H1),
      P("<b>Problem.</b> A courier van with limited capacity leaves a depot (node 0) with parcels for several customers. Parcels have "
        "different urgency and weight. The van cannot carry everything, so the system must decide <i>which parcels go first</i>, "
        "<i>which subset fits best</i>, and <i>in what order to visit the customers</i> using the shortest roads."),
      P("<b>Parcel attributes.</b>", H2),
      tbl([["Attribute", "Meaning", "Used by"],
           ["pid", "Unique parcel id", "Tie-break in sorting"],
           ["dest", "Delivery point (graph node)", "Route planning"],
           ["weight (kg)", "Weight of parcel", "Knapsack weight"],
           ["priority (1-10)", "Business importance", "Sort key, knapsack value"],
           ["deadline (hours)", "Time left for delivery", "Sort key (primary), knapsack value"]], [3.5*cm, 6.5*cm, 6*cm]),
      Spacer(1, .2*cm),
      P("Knapsack value of a parcel = <b>priority x 10 + max(0, 48 - deadline)</b>, so urgent and important parcels are worth more."),
      P("<b>Graph format.</b> Undirected weighted graph stored as an <b>adjacency list</b> "
        "(<font face='Courier'>{u: [(v, w), ...]}</font>), chosen because road networks are sparse. Files: "
        "<font face='Courier'>graph.json</font> = {nodes, edges[u,v,w]}; <font face='Courier'>parcels.csv</font> = pid,dest,weight,priority,deadline."),
      P("<b>Algorithm selection and justification.</b>", H2),
      tbl([[cell("<b>Task</b>"), cell("<b>Algorithm</b>"), cell("<b>Why chosen</b>"), cell("<b>Time / Space</b>")],
           [cell("Prioritise parcels"), cell("Merge sort (key = deadline, -priority, pid)"), cell("Guaranteed O(n log n), stable, no bad worst case (insertion sort is O(n<super>2</super>))"), cell("O(n log n) / O(n)")],
           [cell("Choose parcels for one trip"), cell("0/1 Knapsack - Dynamic Programming"), cell("Parcels cannot be split; greedy is not always optimal; DP gives the exact optimum"), cell("O(nW) / O(nW)")],
           [cell("Shortest path between points"), cell("Dijkstra (binary heap)"), cell("All road weights are positive; efficient on sparse graphs"), cell("O((V+E) log V) / O(V)")],
           [cell("Overall delivery route"), cell("Nearest-Neighbour TSP approximation"), cell("TSP is NP-hard; NN gives a fast, reasonable tour using Dijkstra distances"), cell("O(k(V+E) log V + k<super>2</super>)")]],
          [3.2*cm, 3.8*cm, 6*cm, 3*cm]),
      Spacer(1, .3*cm),
      P("<b>How the parts work together (design).</b>", H2)]
flow = [["1. LOAD DATA", "parcels.csv + graph.json"], ["2. SORT (Merge sort)", "urgent / high-priority parcels first"],
        ["3. KNAPSACK DP", "best subset within van capacity = trip list"], ["4. DIJKSTRA", "shortest path depot-stops and stop-stop"],
        ["5. NN-TSP", "visit nearest unvisited stop, return to depot"], ["6. REPORT + BENCHMARK", "route, length, runtime of each step"]]
ft = Table(flow, colWidths=[5.5*cm, 9.5*cm])
ft.setStyle(TableStyle([("GRID", (0,0), (-1,-1), .6, colors.HexColor("#1a3c6e")), ("BACKGROUND", (0,0), (0,-1), colors.HexColor("#dce6f5")),
                        ("FONTNAME", (0,0), (0,-1), "Helvetica-Bold"), ("FONTSIZE", (0,0), (-1,-1), 9), ("TOPPADDING", (0,0), (-1,-1), 5), ("BOTTOMPADDING", (0,0), (-1,-1), 5)]))
S += [ft, Spacer(1, .2*cm), P("Each stage feeds the next: sorted parcels go to the knapsack; the chosen parcels' destinations become the stops for the route.", B), PageBreak()]

# ---------- phase 2
S += [P("2. Package Prioritization and Box Filling (Phase 2)", H1),
      P("<b>Sorting.</b> Merge sort orders parcels by earliest deadline, then higher priority, then id. It was compared with quick sort and "
        "insertion sort (Section 4); merge sort has the most predictable O(n log n) behaviour and is stable, so it was selected for the pipeline."),
      P("<b>Knapsack.</b> dp[i][c] = best value using the first i sorted parcels with capacity c: "
        "dp[i][c] = max(dp[i-1][c], dp[i-1][c-w<sub>i</sub>] + v<sub>i</sub>). The chosen parcels are recovered by tracing back through the table. "
        "Van capacity for the demo is 40 kg."),
      P("<b>Output evidence (small dataset, 15 parcels):</b>", H2), block(a:=idx("TEST 1")+1, sp), Spacer(1, .3*cm),
      P("<b>Result.</b> The DP selects parcels <b>[5, 2, 11, 9, 12, 14, 7]</b> weighing exactly 40 kg with total value <b>641</b>. "
        "In 10 random tests DP total value was never below the greedy ratio method (12481 vs 12447), and the unit tests confirm DP equals the brute-force optimum on 10 random instances."),
      PageBreak()]

# ---------- phase 3
S += [P("3. Route Maker and Graph Processing (Phase 3)", H1),
      P("The customer graph is held as an adjacency list. For every stop of the selected parcels, Dijkstra computes shortest distances and parents "
        "(so full paths can be printed). The route is then built by <b>nearest-neighbour</b>: from the depot, repeatedly go to the closest unvisited "
        "stop (distance = Dijkstra shortest path), and finally return to the depot."),
      P("<b>Output evidence (Trip 1, small dataset):</b>", H2), block(sp, t2), Spacer(1, .3*cm),
      img(O + "route_map.png", 12.5*cm),
      P("Figure 1: Trip 1 route on the small graph (red edges = road segments used, gold = depot, green = delivery stops).", C),
      P("<b>Result.</b> Final route <b>0 -> 8 -> 6 -> 7 -> 11 -> 9 -> 2 -> 0</b> with total length <b>155</b>. All 15 parcels are served in 4 trips by repeating the "
        "sort/knapsack/route pipeline on the remaining parcels."),
      P("<b>Approximation quality.</b> On 8 small instances where the exact optimum could be found by brute force, NN-TSP was on average "
        "<b>5.6%</b> above optimal (worst case 13.2%), which is acceptable for a fast prototype. NN has no constant worst-case guarantee in general."),
      PageBreak()]

# ---------- phase 4
S += [P("4. Performance Testing and Optimization (Phase 4)", H1),
      P("<b>Test cases.</b> Small dataset (15 parcels, 12 nodes), large dataset (200 parcels, 300 nodes, 200 kg) and generated inputs up to 4000 parcels and 2000 nodes. "
        "Correctness was checked by 5 unit tests (<font face='Courier'>tests.py</font>): all three sorts agree with Python's sorted(), knapsack equals brute force, "
        "Dijkstra matches a hand-solved graph, and the TSP route is valid and never shorter than the exact optimum."),
      P("<b>Large dataset output:</b>", H2), block(t2, pb), Spacer(1, .2*cm),
      P("<b>Sorting runtime (ms):</b>", H2)]
rows = out[idx("Algorithm"):idx("Algorithm") + 4]
S += [Preformatted("\n".join(rows), code), Spacer(1, .2*cm),
      img(O + "chart_sorting.png", 11.5*cm),
      P("Figure 2: Insertion sort grows quadratically (about 4x for 2x input); merge and quick sort grow like n log n.", C),
      P("<b>Pipeline steps for increasing size (ms):</b>", H2),
      Preformatted("\n".join(out[idx("Case"):idx("Case") + 5]), code), Spacer(1, .2*cm),
      img(O + "chart_pipeline.png", 11.5*cm),
      P("Figure 3: Runtime of sort, knapsack and route steps (log scale).", C),
      img(O + "chart_knapsack.png", 15*cm),
      P("Figure 4: Knapsack DP grows linearly with both n and capacity W, as O(nW) predicts.", C),
      img(O + "chart_graph.png", 15*cm),
      P("Figure 5: Dijkstra scales close to linearly with graph size; NN-TSP grows with the number of stops because one Dijkstra is run per stop.", C),
      P("<b>Observations and comparison of steps.</b>", H2),
      P("1. Sorting is the cheapest step (under 10 ms even for 3000 parcels); insertion sort is about 60x slower than merge sort at 4000 parcels.<br/>"
        "2. The knapsack DP cost is proportional to n x W, so it is the main cost if van capacity or parcel count becomes large.<br/>"
        "3. Route building is the most expensive step because it runs Dijkstra from every stop."),
      P("<b>Suggested optimisations.</b>", H2),
      P("- Compute Dijkstra from each stop only once and cache the distance matrix between trips (currently recomputed for each trip).<br/>"
        "- Use a 1-D DP array (O(W) space) when only the best value is needed; keep the 2-D table only for trace-back.<br/>"
        "- Stop Dijkstra early once all required stops are settled.<br/>"
        "- Improve the NN tour with 2-opt, or use Christofides/MST-based 2-approximation for a quality guarantee.<br/>"
        "- Add time windows and multiple vans (vehicle routing) as future work."),
      PageBreak()]

# ---------- phase 5
S += [P("5. Final Report and Demonstration (Phase 5)", H1),
      P("<b>Execution steps.</b>", H2),
      Preformatted("1. unzip Vaibhav_Gupta_2501420009_Capstone.zip\n2. cd Vaibhav_Gupta_2501420009_Capstone\n"
                   "3. pip install matplotlib networkx\n4. python main.py        # demo + benchmarks + charts\n5. python tests.py       # unit tests", code),
      Spacer(1, .3*cm), P("<b>Screenshots (program output traces).</b>", H2),
      img(O + "screenshot_1_sorting_knapsack.png", 14.5*cm), P("Screenshot 1: sorted parcels, knapsack result and DP table.", C),
      img(O + "screenshot_2_routing.png", 14.5*cm), P("Screenshot 2: Dijkstra legs, final route, multi-trip plan.", C),
      img(O + "screenshot_3_large_and_benchmarks.png", 14.5*cm), P("Screenshot 3: large dataset and benchmarks.", C),
      img(O + "screenshot_4_unit_tests.png", 14.5*cm), P("Screenshot 4: all unit tests passing.", C),
      P("<b>Explanation of results.</b>", H2),
      P("The system first ranks parcels by urgency, then uses DP to fill the van with the most valuable load, then converts the chosen destinations into a "
        "short tour using real shortest-path distances. The route length (155 units for trip 1) is the sum of Dijkstra distances between consecutive stops. "
        "Measured runtimes agree with the theoretical complexity of every algorithm."),
      P("<b>Viva-ready complexity summary.</b>", H2),
      tbl([["Algorithm", "Time", "Space", "Note"],
           ["Merge sort", "O(n log n)", "O(n)", "stable, always n log n"],
           ["Insertion sort", "O(n^2)", "O(1)", "only for comparison"],
           ["0/1 Knapsack DP", "O(nW)", "O(nW)", "pseudo-polynomial; exact"],
           ["Dijkstra (heap)", "O((V+E) log V)", "O(V)", "positive weights only"],
           ["NN-TSP", "O(k(V+E) log V + k^2)", "O(k V)", "heuristic, not optimal"]], [4*cm, 4.5*cm, 2.5*cm, 5*cm]),
      Spacer(1, .3*cm),
      P("<b>Originality.</b> All algorithms were implemented from scratch in Python (only the standard library heapq is used for the priority queue); "
        "matplotlib and networkx are used only for charts and drawings. The datasets are generated with fixed random seeds so results are reproducible."),
      P("<b>Conclusion.</b> The prototype integrates sorting, dynamic programming, graph shortest paths and TSP approximation into one working courier planner, "
        "verified for correctness and measured for performance on small and large inputs."),
      Spacer(1, .5*cm), P(f"Submitted by: <b>{NAME}</b> | Roll No. <b>{ROLL}</b>")]

SimpleDocTemplate("docs/Vaibhav_Gupta_2501420009_Capstone_Report.pdf", pagesize=A4, leftMargin=2*cm, rightMargin=2*cm,
                  topMargin=1.8*cm, bottomMargin=2*cm, title="Mini-Courier Planner - Capstone Report",
                  author=f"{NAME} ({ROLL})").build(S, onFirstPage=footer, onLaterPages=footer)
