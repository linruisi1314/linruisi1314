# -*- coding: utf-8 -*-
# 学号：202364096  姓名：林睿思
# 质量分模型与权重敏感性分析
# 运行：python 02_分析/计算脚本/quality_score.py
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
MID = os.path.join(ROOT, '02_分析', '中间结果')

# 六维度得分（来自 analyze.py 全表命中统计，可复算）
S = {'完整性':91.15, '参照完整性':96.99, '一致性':98.48,
     '有效性':89.58, '唯一性':98.08, '及时性':98.17}
W = {'完整性':0.25, '参照完整性':0.20, '一致性':0.20,
     '有效性':0.15, '唯一性':0.10, '及时性':0.10}

def weighted(w):
    return round(sum(w[d]*S[d] for d in w), 2)

def main():
    total = weighted(W)
    print('总体质量分 =', total)
    sens = []
    for d in W:  # 单一维度权重±10个百分点，其余按比例归一化
        for delta in (0.10, -0.10):
            w2 = dict(W); w2[d] = round(W[d]+delta, 4)
            others = [k for k in W if k != d]
            scale = (1-w2[d]) / sum(W[k] for k in others)
            for k in others: w2[k] = W[k]*scale
            t = weighted(w2)
            sens.append({'维度':d, '调整':f'{delta:+.0%}', '新总分':t, '变化':round(t-total,2)})
    out = {'维度得分':S, '权重':W, '总分':total, '敏感性':sens}
    json.dump(out, open(os.path.join(MID,'质量分与敏感性.json'),'w'), ensure_ascii=False, indent=2)
    print('敏感性分析完成，最大波动 ±', max(abs(x['变化']) for x in sens))

if __name__ == '__main__':
    main()
