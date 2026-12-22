from reportlab.platypus import *
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import re
S=getSampleStyleSheet();F=[]
def H(t,l=1):F.append(Paragraph(t,S[f'Heading{l}']))
def P(*ts):
    for t in ts:F.append(Paragraph(t,S['BodyText']))
def T(rows,w=None):
    t=Table([[Paragraph(str(c),S['BodyText']) for c in r] for r in rows],colWidths=w,repeatRows=1)
    t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.4,colors.grey),('BACKGROUND',(0,0),(-1,0),colors.lightgrey),('VALIGN',(0,0),(-1,-1),'TOP')]));F.append(t)

H("CFO memo: Zippto Night Owl")
P("<b>Decision:</b> end free night delivery now. Keep nights in Bengaluru and Mumbai at the Rs 25 fee for a 4-week test with a break-even target. Pause nights in Hyderabad and Gurugram.")
H("Evidence",2)
P("1. Nights lose money since launch: Rs -21.52 contribution per order (day: Rs 97.17). Before the Rs 2,300 store-night cost it is Rs 48.71, so each store needs about 47 night orders a night to break even; it gets 32.7.",
"2. Free delivery buys orders that do not pay: night orders per user rose 14.85%, but margin per user before fixed store cost fell Rs 7.47 (95% CI Rs 1.16 to 13.77). The weekly lift faded from 37% to 0% by week 8. No significant rise in conversion, AOV or daytime orders.",
"3. The loss is concentrated. At the Rs 25 fee (control group, scaled to all users), margin per night order is about Rs +8 in Bengaluru, -1 in Mumbai, -44 in Hyderabad and -48 in Gurugram.")
H("Risks",2)
P("The city figures are projections from half the users, not an observed rollout. Removing a fee waiver may upset users who had it. Eight weeks cannot show long-run retention. Pausing two cities gives up GMV and any habit that forms later. Store cost is assumed avoidable if nights close; committed leases or staff would reduce the saving.")
F.append(PageBreak())
H("Data quality")
P("Rows: 340,249 raw, 336,547 after deduplication, 335,647 after removing test orders (316,981 delivered, 10,005 refunds, 8,661 cancelled).")
T([["Issue","Rows","Fix"],["Duplicate rows (same order_id and status)","3,702","Keep one"],["Test orders (C_TEST_QA, Rs 1)","917 raw; 900 after dedup","Removed"],["Non-standard city spellings, case, spaces","102,359","Trim, lower-case, map to 4 cities"],["legacy_pos timestamps in UTC","102,224","Add 5h30m"],["Refunds as negative rows, IDs ending -R","10,005 clean","Strip suffix, link to order"]],[230,100,150])
H("Unit economics")
P("Net revenue = 22% x (GMV - discount) + delivery fee. Contribution = net revenue - rider cost by hour - Rs 7 packaging - night store cost (16 stores x 56 nights x Rs 2,300, including empty store-nights). Refunds are not deducted, following the cost sheet; deducting 22% of refunded GMV moves night margin before store cost from Rs 48.71 to 45.87.")
T([["Hour band","Bengaluru","Gurugram","Hyderabad","Mumbai","All"],["00-04",-1.8,-50.7,-52.1,-9.4,-21.5],["06-12",97.7,98.1,96.9,97.6,97.6],["12-18",98.9,98.9,97.8,97.9,98.4],["18-22",97.0,98.2,98.2,98.1,97.8],["22-24",88.9,90.3,91.4,90.4,90.0]])
P("There are no delivered orders from 04:00 to 06:00.")
H("Experiment readout")
P("Users: 21,098 free delivery, 20,902 control. City mix (p=0.49) and pre-launch orders (p=0.83) are balanced. Tenure differs by 3 days (p=0.009), small relative to about 255 days.")
T([["Per assigned user unless stated","Free","Control","Difference (95% CI)","p"],["Ordered at night at least once","21.53%","21.18%","+0.35 pp (-0.43 to 1.14)","0.38"],["Night orders","0.747","0.650","+0.097 (0.067 to 0.126)","&lt;0.001"],["Night AOV (per order, clustered by user), Rs","475.54","474.54","+0.99 (-4.21 to 6.19)","0.71"],["Day orders since launch","3.454","3.421","+0.033 (-0.026 to 0.091)","0.28"],["Margin before store cost, all hours, Rs","see note","","-7.47 (-13.77 to -1.16)","0.020"]],[170,55,55,150,45])
P("Margin here excludes the fixed store cost, which the waiver does not change per store. Night margin per order before store cost: Rs 37.26 free, Rs 61.99 control.")
H("Novelty check: weekly lift in night orders",2)
T([["Week","1","2","3","4","5","6","7","8"],["Lift %",37,27,12,14,10,13,8,0]])
P("Could the result be wrong? Users in one city share stores and riders, so groups can affect each other. Eight weekly checks are noisy, and the week 8 interval (-7.5% to 7.4%) does not rule out a small lasting lift.")
H("The 12 questions")
A=["316,981","Bengaluru 32,123,771.74; Mumbai 29,164,027.49; Gurugram 17,017,372.66; Hyderabad 16,815,852.52 (Rs)","16.89%","Night Rs 475.08; day Rs 575.30","Night 80.31%; day 66.58% (night promise is 15 min, day 10)","Night Rs -21.52; day Rs 97.17","Hyderabad, Rs -52.14","85.72%","Night 2.719%; day 1.81%","3,702","102,224","Free 0.747; control 0.650; lift 14.85%"]
Q=re.split(r'(?m)^-- q\d+\n',open('sql/02_questions.sql').read())[1:]
for i,(a,q) in enumerate(zip(A,Q),1):
    H(f"Q{i}. {a}",3);F.append(Preformatted(q.strip(),S['Code'],maxLineLength=80,newLineChars=''))
P("Queries run on the tables built by sql/01_clean.sql.")
H("Bonus: day orders and demand forecast")
P("Free delivery did not significantly raise daytime orders, so there is no evidence it builds a wider habit. Forecast for each of the next 4 weeks: about 3,570 night orders (last 4-week mean, weekly s.d. 47), if the current offer continues. This is a flat run-rate, not a seasonal model; removing free delivery would probably lower it.")
H("AI judgment")
P("AI (Claude) helped write the cleaning SQL, statistics, dashboard and this draft. Checks: row counts reconciled at each step, refunds confirmed to link to delivered orders, store cost total checked at Rs 2,060,800, and pre-launch balance tested.","Where it was wrong: its first refund check matched on order_id directly and showed all 10,005 refunds as unlinked, because refund IDs carry an -R suffix. Stripping the suffix linked every one.")
SimpleDocTemplate("Zippto_Night_Owl_Report.pdf",leftMargin=54,rightMargin=54).build(F)
