import matplotlib.pyplot as plt
import networkx as nx
import matplotlib.font_manager as fm

def draw_technical_route():
    # 手动指定字体路径，确保中文正常显示
    font_path = fm.findfont(fm.FontProperties(family='Microsoft YaHei'))
    font_prop = fm.FontProperties(fname=font_path, size=10)
    
    plt.rcParams['font.sans-serif'] = [font_prop.get_name()]
    plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
    
    G = nx.DiGraph()
    
    # 添加节点
    nodes = {
        "需求分析": "需求分析与系统架构设计",
        "智能合约": "基于 Hyperledger Fabric 的智能合约开发",
        "数据存储": "数据存储与访问管理",
        "资金监管": "资金监管与支付机制",
        "争议解决": "争议解决与合规性分析",
        "模拟实验": "模拟实验与可行性分析",
        "区块链合同管理": "基于区块链的房地产开发合同管理系统"
    }
    
    G.add_nodes_from(nodes.values())
    
    # 添加边
    edges = [
        (nodes["需求分析"], nodes["区块链合同管理"]),
        (nodes["智能合约"], nodes["区块链合同管理"]),
        (nodes["数据存储"], nodes["区块链合同管理"]),
        (nodes["资金监管"], nodes["区块链合同管理"]),
        (nodes["争议解决"], nodes["区块链合同管理"]),
        (nodes["模拟实验"], nodes["区块链合同管理"]),
    ]
    
    G.add_edges_from(edges)
    
    # 绘制图形
    plt.figure(figsize=(10, 6))
    pos = nx.spring_layout(G, seed=42)
    nx.draw(G, pos, with_labels=True, node_color="lightblue", edge_color="gray", node_size=3000, font_size=10, font_family=font_prop.get_name())
    plt.title("基于区块链的房地产开发合同管理技术路线图", fontproperties=font_prop, fontsize=12)
    plt.show()

# 调用函数绘制技术路线图
draw_technical_route()
