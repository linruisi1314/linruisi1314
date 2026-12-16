# -*- coding: utf-8 -*-
# 学号：202364096  姓名：林睿思
# 重绘两张可视化图表（中文正常，150dpi）
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
MID = os.path.join(ROOT, '02_分析', '中间结果')
FP = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
if os.path.exists(FP):
    fm.fontManager.addfont(FP)
    prop = fm.FontProperties(fname=FP)
    plt.rcParams['font.family'] = prop.get_name()
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 150

dims = ['完整性','参照完整性','一致性','有效性','唯一性','及时性']
scores = [91.15, 96.99, 98.48, 89.58, 98.08, 98.17]
weights = [25,20,20,15,10,10]
fig, ax = plt.subplots(figsize=(12,6))
x = np.arange(len(dims)); w = 0.38
b1 = ax.bar(x-w/2, scores, w, color='#4472C4', label='维度得分')
ax2 = ax.twinx()
b2 = ax2.bar(x+w/2, weights, w, color='#ED7D31', label='权重(%)')
ax.set_xticks(x); ax.set_xticklabels(dims)
ax.set_ylim(0,105); ax2.set_ylim(0,35)
ax.set_title('图1 按质量维度的得分与权重对比')
for b,v in zip(b1,scores): ax.text(b.get_x()+b.get_width()/2, v+1, f'{v}', ha='center', fontsize=9)
fig.tight_layout()
fig.savefig(os.path.join(MID,'图1_按质量维度的得分对比.png'), dpi=150, bbox_inches='tight')
print('图1已生成')
