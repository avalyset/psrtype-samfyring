# SPDX-License-Identifier: Apache-2.0
# NL 2023 A75 B05 total and the two derived routes, from raw A75.
import effekt_per_sone as e
_,tot,n=e.last('a75-plnlcz-2023','NL',{2023}); b=tot['B05']/1000
r=[3775.3,0.31*b,b-8450]
print(f"docs={n} B05={b:.1f} route2=0.31*B05={r[1]:.1f} route3=B05-8450={r[2]:.1f} spread=(max-min)/min={100*(max(r)-min(r))/min(r):.2f}% (max-min)/max={100*(max(r)-min(r))/max(r):.2f}%")
