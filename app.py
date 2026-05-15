from pyvis.network import Network
import networkx as nx
import re
import random
import os
# from relation import Relator

# class Node(Relator):
#     # child, parent is hierarchy, example, relation
#     def __mul__(self, other):
        
        
        


# class Example(Relator):
#     # parent is node
#     # relation is nodes
#     pass

# class Hierarchy(Relator):
#     # parent is node
#     # relation is nodes
#     pass

# class Relation(Relator):
#     # child is function
#     # relation is nodes
#     pass

# acid = Node("Acid")

def load_file(name):
    actual_name = name
    if not name.endswith(".ns"):
        actual_name = name + ".ns"
    with open(actual_name) as f:
        text = f.read()
        return text.splitlines()
def load_directory(name):
    temp_lines = []
    for i in os.listdir(name):
        if i.endswith(".ns"):
            temp_lines += load_file(name+i[:-3])
        elif os.path.isdir(os.path.join(name, i)):
            temp_lines += load_directory(name+i+"/")
    return temp_lines

def load_lines(filename):
    if filename[-1] == "/":
        return load_directory(filename)
    else:
        return load_file(filename)

def make_graph(filename="./notes/"):
    lines = load_lines(filename)

    G = nx.DiGraph()
    def add_node(name):
        short = name.split("|")[0].strip()
        G.add_node(name, label=short, shape="ellipse")
        return short

    for i in lines:
        if ":" in i:
            name = i.split(":")[0].strip()
            value = i.split(":")[1].strip()
            add_node(name.strip())
            if ">" in value:
                values = value.split(">")
                G.add_node(i, label=values[1], shape="box") # named property
                G.add_edge(name, i, label=values[0], dashes=True)
            else:
                values = re.findall(r"\[[^]]+]",value)
                if len(values) == 0:
                    G.add_node(i, label=value, shape="box") # property
                    G.add_edge(name, i, dashes=True) 
                elif len(values) == 1:
                    values = values[0].split(",")
                    if len(values) == 1:
                        add_node(values[0][1:-1]) # one connection
                        G.add_edge(name, values[0][1:-1], label="...".join(re.split(r"\[[^]]+]",value)), dashes=True)
                    else:
                        G.add_node(i, label="...".join(re.split(r"\[[^]]+]",value)), shape="box")# list of connections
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
                        add_node(j.strip())
                        G.add_edge(i, j.strip(), arrows="", dashes=True)
        elif ">" in i:
            name = i.split(">")[0]
            value = i.split(">")[1]
            add_node(name.strip())
            if "," in value:
                for j in value.split(","):
                    if j != "":
                        add_node(j.strip())
                        G.add_edge(name.strip(), j.strip())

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

    net = Network(directed=True)
    net.from_nx(G)
    # net.show(filename+".html",notebook=False)
    return net

def test(filename="./notes/",shuffle=True):
    lines = load_lines(filename)
    ordered_lines = []
    if shuffle:
        while lines:
            index = random.randrange(len(lines))
            def add_line(ind):
                element = lines.pop(ind)
                ordered_lines.append(element)
                values = re.findall(r"\[([^]]+)]", element)
                values.append(element.split(">")[0].split(":")[0].strip())
                next_indices = [next_index for next_index, line in enumerate(lines) if line.startswith(tuple(values))]
                if len(next_indices) != 0:
                    add_line(random.choice(next_indices))
            add_line(index)
    else:
        ordered_lines = lines

    for i in ordered_lines:
        if ":" in i:
            name = i.split(":")[0].strip()
            value = i.split(":")[1].strip()
            
            if ">" in value:
                values = value.split(">")
                inp = input(f"What is {name} {values[0]}? ")
                if inp.strip() == values[1].strip():
                    print("Correct!")
                else:
                    print(f"Wrong! The answer is {values[1].strip()}")
            else:
                values = re.findall(r"\[[^]]+]",value)
                if len(values) == 0:
                    inp = input(f"What is {name}? ")
                    if inp.strip() == value.strip():
                        print("Correct!")
                    else:
                        print(f"Wrong! The answer is {value.strip()}")
                elif len(values) == 1:
                    values = values[0].split(",")
                    if len(values) == 1:
                        inp = input(f"{name} {re.sub(r'\[[^]]+]', '...', value)}? ")
                        if inp.strip() == values[0][1:-1].strip():
                            print("Correct!")
                        else:
                            print(f"Wrong! The answer is {values[0][1:-1]}")
                    else:
                        inp = input(f"List {name} {re.sub(r'\[[^]]+]', '...', value)} (separate by commas): ")
                        answers = [v.strip(" []") for v in values]
                        given = [v.strip() for v in inp.split(",")]
                        correct = True
                        for v in given:
                            if v not in answers:
                                correct = False
                            else:
                                answers.remove(v)
                        if correct and len(answers) == 0:
                            print("Correct!")
                        else:
                            print(f"Wrong! The answers are {', '.join(answers)}")
                else:
                    question = random.choice(values)
                    inp = input(f"{name} {value.replace(question, '...').strip(' []')}? ")
                    questions = question.strip(" []").split(",")
                    given = [v.strip() for v in inp.split(",")]
                    correct = True
                    for v in given:
                        if v not in questions:
                            correct = False
                        else:
                            questions.remove(v)
                    if correct and len(questions) == 0:
                        print("Correct!")
                    else:
                        print(f"Wrong! The answers are {', '.join(questions)}")
                    
                    
        elif ">" in i:
            name = i.split(">")[0]
            value = i.split(">")[1]
            if "," in value:
                values = value.split(",")
                if "" in values:
                    del values[-1]
                inp = input(f"{", ".join(values).strip()} are examples of? ")
                if inp.strip() == name.strip():
                    print("Correct!")
                else:
                    print(f"Wrong! The answer is {name}")

            elif "/" in value:
                values = value.split("/")
                random.shuffle(values)
                inp = input(f"{name} can be {values[0].strip()},... ")
                del values[0]
                answers = [v.strip() for v in values]
                given = [v.strip() for v in inp.split(",")]
                correct = True
                for v in given:
                    if v not in answers:
                        correct = False
                    else:
                        answers.remove(v)
                if correct and len(answers) == 0:
                    print("Correct!")
                else:
                    print(f"Wrong! The answers are {', '.join(values)}")
                
# test()
# graph = make_graph()
# graph.show(filename+".html",notebook=False)
# st.iframe(make_graph())

# print(len(lines))