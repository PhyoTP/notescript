from pyvis.network import Network
import networkx as nx
import re
import random

filename="chem/acidbases"
with open(filename+".ns") as f:
    text = f.read() 
    G = nx.DiGraph()
    def add_node(name):
        short = name.split("|")[0].strip()
        G.add_node(name, label=short, shape="ellipse")
        return short



    for i in text.splitlines():
        if ":" in i:
            name = i.split(":")[0].strip()
            value = i.split(":")[1].strip()
            add_node(name.strip())
            if ">" in value:
                values = value.split(">")
                G.add_node(i, label=values[1], shape="box") # named property
                G.add_edge(name, i, label=values[0], dashes=True)
            else:
                values = re.findall(r"\[[^\]]+\]",value)
                if len(values) == 0:
                    G.add_node(i, label=value, shape="box") # property
                    G.add_edge(name, i, dashes=True) 
                elif len(values) == 1:
                    values = values[0].split(",")
                    if len(values) == 1:
                        add_node(values[0][1:-1]) # one connection
                        G.add_edge(name, values[0][1:-1], label="...".join(re.split(r"\[[^\]]+\]",value)), dashes=True)
                    else:
                        G.add_node(i, label="...".join(re.split(r"\[[^\]]+\]",value)), shape="box")# list of connections
                        G.add_edge(name, i, dashes=True)
                        for j in values:
                            j = j.strip(" []")
                            add_node(j)
                            G.add_edge(i, j, dashes=True)
                else:
                    for idx, v in enumerate(values):
                        if "," in v:
                            divided = v.split(",")
                            values += divided
                            del values[idx]
                    values = [v.strip(" []") for v in values]
                    G.add_node(i, label=value, shape="box")# multiple connections
                    G.add_edge(name, i, dashes=True)
                    for j in values:
                        print(j.strip())
                        add_node(j.strip())
                        G.add_edge(i, j.strip(), arrows="", dashes=True)
        elif ">" in i:
            name = i.split(">")[0]
            value = i.split(">")[1]
            add_node(name.strip())
            if "," in value:
                G.add_node(i, label="examples", shape="box")
                G.add_edge(name.strip(), i, dashes=True)
                for j in value.split(","):
                    if j != "":
                        add_node(j.strip())
                        G.add_edge(i, j.strip())

            elif "/" in value:
                nodes = [j.strip() + "|" + name for j in value.split("/")]
                labels = [j.strip() for j in value.split("/")]
                G.add_node(i, label="types", shape="box")
                G.add_edge(name.strip(), i, dashes=True)
                for node, label in zip(nodes, labels):
                    if label != "":
                        G.add_node(node, label=label, shape="ellipse")

                for node in nodes:
                    if node[0] != "|":
                        G.add_edge(i, node)
def make_graph():
    net = Network(directed=True)
    net.from_nx(G)
    net.show(filename+".html",notebook=False)

def test(shuffled=True):
    edges = list(G.edges(data=True))
    if shuffled:
        random.shuffle(edges)
    for edge in edges:
        print(edge)
        if "/" in edge[0] or "," in edge[1]:
            continue
        if "," in edge[0]:
            group = edge[0].split(">")[0].strip()
            question = edge[1]
            inp = input(question + " is a type of: ")
            if inp.strip().lower() in [i.strip().lower() for i in group.split(",")]:
                print("Correct!")
            else:
                print("Wrong! Correct answer is one of: " + group)
            continue
        if "/" in edge[1]:
            group = edge[0]
            answers = edge[1].split(">")[1].strip().split("/")
            inp = input(group + " has types: ")
            inp = [i.strip().lower() for i in inp.split("/")]
            correct = True
            for answer in answers:
                if answer.strip().lower() not in inp:
                    correct = False
                else:
                    inp.remove(answer.strip().lower())
            if correct:
                if len(inp) > 0:
                    print("Wrong! Extra incorrect answers: " + ", ".join(inp))
                else:
                    print("Correct!")
            else:
                print("Wrong! Correct answers are: " + ", ".join(answers))
            continue
        if ":" in edge[1]:
            if ">" in edge[1]:
                question = edge[1].split(">")[0].strip()
                answer = edge[1].split(">")[1].strip()
                inp = input("'s ".join(question.split(":")) + " is: ")
                if inp.strip().lower() == answer.strip().lower():
                    print("Correct!")
                else:
                    print("Wrong! Correct answer is: " + answer)
                continue
            elif "[" in edge[1]:
                if "arrows" in edge[2]:
                    inp = input(edge[1].replace(":","").replace(edge[0],"..."))
                    if inp.strip().lower() == edge[0].strip().lower():
                        print("Correct!")
                    else:
                        print("Wrong! Correct answer is: " + edge[0])
                    continue
                else:
                    value = edge[1].split(":")[1].strip()
                    question = "...".join(re.split(r"\[[^\]]+\]",value))
                    answers = re.findall(r"\[[^\]]+\]",value)
                    answers = [i[1:-1].strip().lower() for i in answers]
                    inp = input(edge[0] + " " + question)
                    inp = [i.strip().lower() for i in inp.split(",")]
                    if answers == inp:
                        print("Correct!")
                    else:
                        print("Wrong! Correct answers are: " + ", ".join(answers))
                    continue
            else:
                answer = edge[1].split(":")[1].strip()
                inp = input(edge[0] + " is: ")
                if inp.strip().lower() == answer.strip().lower():
                    print("Correct!")
                else:
                    print("Wrong! Correct answer is: " + answer)
                continue
        if "label" in edge[2]:
            inp = input(edge[0] + " " + edge[2].get("label",""))
            if inp.strip().lower() == edge[1].strip().lower():
                print("Correct!")
            else:
                print("Wrong! Correct answer is: " + edge[1])
            continue
# test()
# for i in list(G.edges(data=True)):
#     print(i)
make_graph()