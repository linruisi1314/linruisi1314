# -*- coding: utf-8 -*-
# 学号：202364096  姓名：林睿思
# 主分析脚本：人工基准台账 + 9条质量规则 + 全表命中统计
# 运行：在交付包根目录执行 python 02_分析/计算脚本/analyze.py
import os, re, json
from datetime import datetime
import pandas as pd
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
RAW  = os.path.join(ROOT, '01_数据', '原始数据')
MID  = os.path.join(ROOT, '02_分析', '中间结果')
os.makedirs(MID, exist_ok=True)

def num(s): return pd.to_numeric(s, errors='coerce')
def parse_date(s):
    s = str(s).strip()
    for pat, fmt in [(r'^\d{4}-\d{1,2}-\d{1,2}$','%Y-%m-%d'),
                     (r'^\d{4}/\d{1,2}/\d{1,2}$','%Y/%m/%d'),
                     (r'^\d{4}\.\d{1,2}\.\d{1,2}$','%Y.%m.%d'),
                     (r'^\d{4}年\d{1,2}月\d{1,2}日$','%Y年%m月%d日'),
                     (r'^\d{1,2}/\d{1,2}/\d{4}$','%d/%m/%Y')]:
        if re.match(pat, s):
            try: return datetime.strptime(s, fmt)
            except ValueError: return None
    return None

def main():
    prod = pd.read_csv(os.path.join(RAW,'products.csv'), dtype=str, keep_default_na=False)
    cust = pd.read_csv(os.path.join(RAW,'customers.csv'), dtype=str, keep_default_na=False)
    o    = pd.read_csv(os.path.join(RAW,'orders.csv'),    dtype=str, keep_default_na=False)
    N = len(o); base = datetime(2026,12,1)
    q = o.copy()
    for c in ['quantity','unit_price','discount_rate','pay_amount','cost_amount']:
        q[c+'_n'] = num(o[c])
    q['odate'] = o['order_date'].map(parse_date)
    q['cdate'] = pd.to_datetime(o['created_at'], format='%Y-%m-%d %H:%M:%S', errors='coerce').dt.normalize()
    dup_mask = o.duplicated(['order_id','line_no'], keep=False)
    q['expect'] = (q['unit_price_n']*q['quantity_n']*(1-q['discount_rate_n'])).round(2)
    q['amtdiff'] = (q['pay_amount_n']-q['expect']).round(2)
    cids = set(cust.customer_id); pids = set(prod.product_id)
    STD = {'线上','线下','小程序','电商'}

    rules = {}
    rules['R1'] = dup_mask
    rules['R2'] = o['customer_id'].eq('')
    rules['R3'] = o['cost_amount'].eq('')
    rules['R4'] = ~o['channel'].isin(STD)
    rules['R5'] = o['customer_id'].ne('') & ~o['customer_id'].isin(cids)
    rules['R6'] = ~o['product_id'].isin(pids)
    rules['R7'] = q['amtdiff'].abs().gt(0.02)
    rules['R8'] = (q['odate']>q['cdate']) | (q['odate']>base)
    rules['R9'] = q['quantity_n'].le(0) | q['unit_price_n'].le(0) | q['pay_amount_n'].lt(0)
    counts = {k:int(v.sum()) for k,v in rules.items()}
    print('规则命中:', counts)

    # 六类问题（人工基准口径）
    q['EMPTY']  = o['customer_id'].eq('') | o['cost_amount'].eq('')
    q['DUP']    = dup_mask
    q['ORPHAN'] = (o['customer_id'].ne('') & ~o['customer_id'].isin(cids)) | (~o['product_id'].isin(pids))
    q['FORMAT'] = ~o['channel'].isin(STD) | ~o['order_date'].str.match(r'^\d{4}-\d{2}-\d{2}$')
    q['AMOUNT'] = q['amtdiff'].abs().gt(0.02) | q['quantity_n'].le(0) | q['unit_price_n'].le(0) | q['pay_amount_n'].lt(0)
    q['TIME']   = rules['R8']
    SIX = ['EMPTY','DUP','ORPHAN','FORMAT','AMOUNT','TIME']
    six_counts = {c:int(q[c].sum()) for c in SIX}

    # 40行人工台账（种子20261015）
    s = o.sample(n=40, random_state=20261015)
    ledger = []
    for i in sorted(s.index.tolist()):
        ledger.append({'源表行号': i+2,
                       '订单号-行号': f"{o.at[i,'order_id']}-{o.at[i,'line_no']}",
                       '六类问题': '、'.join(c for c in SIX if q.at[i,c]) or '正常',
                       '命中规则': '、'.join(r for r in rules if rules[r].iloc[i]) or '-',
                       '是否问题行': '是' if any(q.at[i,c] for c in SIX) else '否'})
    led = pd.DataFrame(ledger)
    led.to_csv(os.path.join(MID,'40行人工台账.csv'), index=False, encoding='utf-8-sig')

    res = {'n':N, 'rule_counts':counts, 'six_counts':six_counts,
           'any_problem': int(q[SIX].any(axis=1).sum()),
           'dup_rows':int(dup_mask.sum()),
           'orphan_c':int(rules['R5'].sum()), 'orphan_p':int(rules['R6'].sum()),
           'neg_pay':int((q['pay_amount_n']<0).sum()),
           'zero_price':int((q['unit_price_n']==0).sum()),
           'qty_le0':int((q['quantity_n']<=0).sum()),
           'amt_bad':int(rules['R7'].sum()),
           'time_invert':int((q['odate']>q['cdate']).sum()),
           'future':int((q['odate']>base).sum())}
    json.dump(res, open(os.path.join(MID,'巡检结果.json'),'w'), ensure_ascii=False, indent=2)
    print('结果已保存，全表至少一类问题行:', res['any_problem'])

if __name__ == '__main__':
    main()
