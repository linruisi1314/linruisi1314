# -*- coding: utf-8 -*-
# 学号：202364096  姓名：林睿思
# 数据清洗脚本：从 原始数据/ 读取，结果另存到 清洗后数据/，不修改原始文件
# 运行方式：在交付包根目录执行 python 01_数据/清洗脚本/clean.py
import os, re, csv
from datetime import datetime
import pandas as pd

# 相对路径：以脚本所在位置向上两级定位交付包根目录，无硬编码绝对路径
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
RAW  = os.path.join(ROOT, '01_数据', '原始数据')
OUT  = os.path.join(ROOT, '01_数据', '清洗后数据')
os.makedirs(OUT, exist_ok=True)

def norm_date(s):
    s = str(s).strip()
    pats = [(r'^\d{4}-\d{1,2}-\d{1,2}$','%Y-%m-%d'),
            (r'^\d{4}/\d{1,2}/\d{1,2}$','%Y/%m/%d'),
            (r'^\d{4}\.\d{1,2}\.\d{1,2}$','%Y.%m.%d'),
            (r'^\d{4}年\d{1,2}月\d{1,2}日$','%Y年%m月%d日'),
            (r'^\d{1,2}/\d{1,2}/\d{4}$','%d/%m/%Y')]
    for pat, fmt in pats:
        if re.match(pat, s):
            try: return datetime.strptime(s, fmt).strftime('%Y-%m-%d')
            except ValueError: return ''
    return ''

def main():
    prod = pd.read_csv(os.path.join(RAW,'products.csv'), dtype=str, keep_default_na=False)
    cust = pd.read_csv(os.path.join(RAW,'customers.csv'), dtype=str, keep_default_na=False)
    ords = pd.read_csv(os.path.join(RAW,'orders.csv'),    dtype=str, keep_default_na=False)
    cmap_df = pd.read_csv(os.path.join(RAW,'channel_map.csv'), dtype=str, keep_default_na=False)
    cmap = dict(zip(cmap_df['旧值'], cmap_df['新值']))
    print('原始行数 prod/cust/orders:', len(prod), len(cust), len(ords))

    # 1) 订单表：去完全重复行（保留首行），渠道映射，日期归一
    dup = ords.duplicated(keep='first')
    print('删除完全重复行:', int(dup.sum()))
    o = ords[~dup].copy()
    o['order_date_raw'] = o['order_date']
    o['channel_raw'] = o['channel']
    o['order_date'] = o['order_date'].map(norm_date)
    o['channel'] = o['channel'].map(lambda x: cmap.get(x, x))
    o.to_csv(os.path.join(OUT,'orders_clean.csv'), index=False, encoding='utf-8-sig')
    print('清洗后订单行数:', len(o), ' 渠道取值:', sorted(o['channel'].unique().tolist()))

    # 2) 商品表：品类去首尾空格，保留原值
    p = prod.copy()
    p['category_raw'] = p['category']
    p['category'] = p['category'].str.strip()
    p.to_csv(os.path.join(OUT,'products_clean.csv'), index=False, encoding='utf-8-sig')

    # 3) 客户表：注册日期/生日归一，保留原值
    c = cust.copy()
    for col in ['register_date','birthday']:
        c[col+'_raw'] = c[col]
        c[col] = c[col].map(norm_date)
    c.to_csv(os.path.join(OUT,'customers_clean.csv'), index=False, encoding='utf-8-sig')
    print('清洗完成，结果已保存到:', OUT)

if __name__ == '__main__':
    main()
