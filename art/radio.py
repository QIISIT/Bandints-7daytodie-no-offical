from pathlib import Path
src=(Path(__file__).resolve().parent/'studio.py').read_text()
exec(src.split('tag();card(False)')[0])
begin('rmIntel','Перехват',(0,0,.065),(11,-22,19))
box('Каркас',(0,0,0),(.98,1.25,.381),black,.096)
box('Передняя панель',(0,.012,.155),(.91,1.161,.16),olive,.054)
box('Верх',(0,.562,.039),(1.01,.167,.375),steel,.033)
box('Накладка',(0,.251,.248),(.801,.345,.064),black,.024)
box('Окошко',(0,.241,.286),(.712,.251,.027),gold,.012)
for j in range(15):
    box('Шкала',(-.307+.043*j,.253,.305),(.012,.09 if j%4==0 else .048,.01),txt)
box('Засечка',(.067,.231,.313),(.023,.207,.015),crimson)
for j in range(6):
    box('Динамик',(-.153,.001-.06*j,.242),(.427,.036,.026),black,.011)
disk('Регулятор',(.246,-.164,.259),.145,.137,steel,.019)
disk('Ручка',(.246,-.164,.326),.119,.099,black,.013)
box('Метка',(.246,-.108,.384),(.022,.092,.011),red,.003)
box('Бирка',(0,-.45,.241),(.92,.154,.027),red,.009)
logo(.005,-.451,.265,.253,ivory)
for i in [-1,1]:rivet(.361*i,-.45,.265)
disk('Антенна',(-.303,.913,0),.045,.631,black,.016,(m.pi/2,0,0))
disk('Контакт',(-.303,.722,0),.106,.188,bronze,.013,(m.pi/2,0,0))
disk('Кнопка',(.276,.704,0),.117,.133,red,.021,(m.pi/2,0,0))
for sign in (-1,1):
    for j in range(3):box('Защита',(sign*.482,.226-.218*j,.002),(.064,.119,.266),leather,.014)
for j in range(3):line('Шнур',[(.386,.601,.051),(.669,.674-j*.017,.056),(.715,.054,.047),(.631,-.36,.006),(.461,-.42,.016)],.015,red)
exec('root=None;col=stage'+src.split('tag();card(False);card(True);case();chart();torch()')[1].split('root=None;col=stage')[1].split('for C,H in sets.values():C.hide_render=False')[0])
s.render.resolution_x=s.render.resolution_y=650
render(art/'Radio.png')
s.render.filepath='//Radio.png'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(art/'RedMile-Radio.blend'),compress=True)
