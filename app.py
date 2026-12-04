from flask import Flask, jsonify, request, render_template
import sqlite3, calendar
from pathlib import Path
app=Flask(__name__)
DB=Path(__file__).with_name('velora.db')
@app.route('/')
def home():
    return render_template('index.html')
@app.route('/api/dashboard')
def dashboard():
    # Validate optional IDs and use bound SQL parameters.
    filters=[]; params=[]
    for key,col,maximum in [('branch_id','s.branch_id',5),('category_id','p.category_id',4)]:
        if key in request.args:
            try: value=int(request.args[key])
            except ValueError: return jsonify(error=f'Invalid {key}'),400
            if not 1<=value<=maximum: return jsonify(error=f'Invalid {key}'),400
            filters.append(col+' = ?'); params.append(value)
    where=' AND '.join(filters) or '1=1'
    base=' FROM sales s JOIN products p ON p.product_id=s.product_id JOIN branches b ON b.branch_id=s.branch_id JOIN categories c ON c.category_id=p.category_id WHERE '+where
    rev='SUM(s.quantity*s.unit_price)'; cost='SUM(s.quantity*s.unit_cost)'
    with sqlite3.connect(DB) as db:
        def query(sql, args=params): return db.execute(sql,args).fetchall()
        def grouped(label,group,metric=rev,order=''):
            return query('SELECT '+label+', '+metric+base+' GROUP BY '+group+order)
        revenue,cogs,units,branches=query(f'SELECT COALESCE({rev},0), COALESCE({cost},0), COALESCE(SUM(s.quantity),0), COUNT(DISTINCT s.branch_id)'+base)[0]
        # Aggregate expenses separately to avoid multiplying expenses by sales rows.
        branch_rows=query(f'SELECT b.branch_id,b.branch_name,{rev},{cost}'+base+' GROUP BY b.branch_id ORDER BY b.branch_id')
        branch_profit=[]; total_exp=0
        for bid,name,r,c in branch_rows:
            operating=query('SELECT COALESCE(SUM(amount),0) FROM expenses WHERE branch_id=?',[bid])[0][0]
            if 'category_id' in request.args:
                all_rev=query('SELECT COALESCE(SUM(quantity*unit_price),0) FROM sales WHERE branch_id=?',[bid])[0][0]
                operating*=r/all_rev if all_rev else 0
            expense=c+operating; total_exp+=expense
            branch_profit.append(dict(branch=name,profit=round(r-expense,2),expenses=round(expense,2)))
        months=dict(grouped("strftime('%m',s.sale_date)","strftime('%m',s.sale_date)"))
        return jsonify(kpis=dict(revenue=round(revenue,2),expenses=round(total_exp,2),profit=round(revenue-total_exp,2),units=units,branches=branches),branchRevenue=[dict(branch=n,revenue=round(v,2)) for n,v in grouped('b.branch_name','b.branch_id',order=' ORDER BY b.branch_id')],categoryRevenue=[dict(category=n,revenue=round(v,2)) for n,v in grouped('c.category_name','c.category_id',order=' ORDER BY c.category_id')],monthlyRevenue=[dict(month=calendar.month_abbr[m],revenue=round(months.get(f'{m:02}',0),2)) for m in range(1,13)],branchProfit=branch_profit,topProducts=[dict(product=n,units=v) for n,v in grouped('p.product_name','p.product_id','SUM(s.quantity)',' ORDER BY 2 DESC,p.product_id LIMIT 5')])
if __name__=='__main__': app.run(debug=False)
