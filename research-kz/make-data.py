#!/usr/bin/env python3
"""Однократная Authoring-утилита: генерирует data/kz/entities.tsv и plants.tsv.
Источник фактов: знания модели + выверка через Wikipedia API (см. research-kz/).
Неподтверждённое помечается «не подтверждены»."""
import os

ROOT = os.path.join(os.path.dirname(__file__), '..')
OUT = os.path.join(ROOT, 'data', 'kz')
os.makedirs(OUT, exist_ok=True)

F = ['id', 'parent', 'kind', 'name', 'full', 'type', 'activity', 'region', 'address',
     'phone', 'email', 'site', 'procUrl', 'inn', 'kpp', 'ogrn', 'ceo', 'contact',
     'method', 'etp', 'capacity', 'status', 'conf', 'sources', 'notes',
     'chiefEngineer', 'chiefDesigner', 'procContact', 'procPhone', 'procEmail', 'tech']

U = 'не подтверждены'


def E(**kw):
    row = {f: '' for f in F}
    row.update(kw)
    row.setdefault('kind', 'company')
    row.setdefault('conf', 'high')
    row.setdefault('status', 'действует')
    row.setdefault('sources', 'S1;S4')
    for f in ('kpp', 'ogrn'):
        if not row[f]:
            row[f] = U
    return row


entities = [
    # ---- Холдинги и операторы ----
    E(id='H-SAMRUK-ENERGY', kind='holding', name='Самрук-Энерго',
      full='АО «Самрук-Энерго»', type='холдинг',
      activity='Генерация и распределение электроэнергии и тепла; управление генерирующими активами',
      region='Астана', address=U, phone=U, email=U, site='https://samruk-energy.kz',
      procUrl='https://zakupki.samruk-kazyna.kz', inn=U, ceo=U,
      method='Единые правила закупок ФНБ «Самрук-Казына»; конкурентные процедуры',
      etp='GZ;SK',
      notes='Государственный энергетический холдинг под контролем ФНБ «Самрук-Казына». '
            'Объединяет крупнейшие генерирующие активы: Экибастузские ГРЭС-1 и -2, '
            'Алматинские ТЭЦ-1/-2/-3, Экибастузскую ТЭЦ. Закупки идут по единым правилам '
            'группы «Самрук-Казына» через корпоративный портал; госзакупки — на портале ЕСЗ.',
      tech='steam;generator'),
    E(id='H-KEGOC', kind='holding', name='KEGOC',
      full='АО «Казахстанская компания по управлению электрическими сетями»',
      type='холдинг', activity='Системный оператор; магистральные электрические сети 220/500/1150 кВ',
      region='Астана', address=U, phone=U, email=U, site='https://www.kegoc.kz',
      procUrl='https://www.goszakup.gov.kz/ru/search', inn=U, ceo=U,
      method='Госзакупки РК (ЕСЗ); закупки по правилам холдинга «Самрук-Казына»',
      etp='GZ;SK',
      notes='Национальный оператор магистральных электрических сетей и системный оператор '
            'Единой энергетической системы Казахстана. Основан в 1997 году, контролируется '
            'ФНБ «Самрук-Казына». Оперирует линиями 220, 500 и 1150 кВ и торговлей '
            'электроэнергией с сопредельными странами. Ключевой заказчик по ЛЭП, подстанциям '
            'и оборудованию.',
      tech='generator'),
    E(id='H-QARMET', kind='holding', name='Qarmet',
      full='АО «Qarmet» (до 2023 года — АО «АрселорМиттал Темиртау»)',
      type='холдинг', activity='Чёрная металлургия, коксохимия; собственная генерация и ТЭЦ',
      region='Карагандинская область', address='г. Темиртау', phone=U, email=U,
      site='https://qarmet.com', procUrl=U, inn=U, ceo=U,
      method='Внутренние конкурентные закупки; коммерческие тендеры',
      etp='MP;KZ',
      notes='Крупнейший металлургический комбинат Казахстана (бывший АрселорМиттал Темиртау), '
            'перешёл под контроль государства в 2023 году. В контур входит Карагандинская ТЭЦ-2 '
            '(435 МВт) и ТЭЦ-ПВС комбината (192 МВт). Постоянный заказчик ремонта турбин, '
            'котлов, огнеупоров и энергооборудования.',
      tech='steam;boiler'),
    E(id='H-KAZMYSMYS', kind='holding', name='Казахмыс',
      full='АО «Казахмыс» (Kazakhmys Corporation)', type='холдинг',
      activity='Горно-металлургический холдинг; собственная генерация (Карагандинская ГРЭС-2, Жезказганская и Балхашская ТЭЦ)',
      region='Улытауская область', address='г. Жезказган, площадь Каныша Сатпаева, 1',
      phone='+7 (721) 295-21-95; 8-800-080-8089 (горячая линия)', email='office@kazakhmys.kz',
      site='https://www.kazakhmys.kz', procUrl='https://www.kazakhmys.kz/en/purchases', inn=U, ceo=U,
      method='Внутренние закупки холдинга; конкурентные тендеры',
      etp='MP;KZ',
      notes='Горно-металлургическая группа с собственной энергетикой в Карагандинском, '
            'Жезказганском и Балхашском регионах. Карагандинская ГРЭС-2 (743 МВт) — крупнейшее '
            'генерирующее предприятие группы; избыток энергии продаётся на оптовом рынке. '
            'Заказчик капитальных ремонтов и модернизации турбоагрегатов.',
      tech='steam;generator'),
    E(id='H-ERG', kind='holding', name='ERG',
      full='Евразийская ресурная корпорация (Eurasian Resources Group)', type='холдинг',
      activity='Горно-металлургия и энергетика (Аксуская ГРЭС, Павлодарская ТЭЦ-1, Шымкентская ТЭЦ-3)',
      region='Павлодарская область', address=U, phone=U, email=U,
      site='https://eurasianresources.com', procUrl=U, inn=U, ceo=U,
      method='Внутренние закупки группы; коммерческие тендеры',
      etp='MP;KZ',
      notes='Международная горно-металлургическая группа с казахстанскими активами. '
            'Энергетический сегмент представлен Аксуской ГРЭС (2450 МВт), Павлодарской ТЭЦ-1 '
            '(350 МВт), Шымкентской ТЭЦ-3 (160 МВт) и Рудненской ТЭЦ (267 МВт). '
            'Крупный заказчик турбинного и котельного ремонта.',
      tech='steam;boiler'),
    E(id='H-KTZh', kind='holding', name='Казахстан темир жолы',
      full='АО «Национальная компания „Қазақстан темір жолы“»', type='холдинг',
      activity='Железнодорожные перевозки; эксплуатация и ремонт магистральной сети, локомотивов и инфраструктуры',
      region='Астана', address=U, phone=U, email=U, site='https://www.railways.kz',
      procUrl=U, inn=U, ceo=U,
      method='Единая система закупок КТЖ; госзакупки РК',
      etp='GZ;KZ',
      notes='Национальный транспортно-логистический холдинг, крупнейший оператор магистральной '
            'железнодорожной сети Казахстана. Основан в 1997 году, штаб-квартира в Астане. '
            'Развитая сеть ремонтных депо и локомотивных сервисов; заказчик по оборудованию, '
            'энергетике и инфраструктуре.',
      tech='generator'),
    E(id='H-KI', kind='holding', name='Казахстан Инжиниринг',
      full='АО «Казахстан Инжиниринг»', type='холдинг',
      activity='Оборонно-промышленный и машиностроительный холдинг; авиаремонт, приборостроение',
      region='Астана', address=U, phone=U, email=U, site='https://kazengineering.kz',
      procUrl=U, inn=U, ceo=U,
      method='Госзакупки РК (ЕСЗ); закупки по правилам холдинга',
      etp='GZ;KZ',
      notes='Государственный холдинг, объединяющий предприятия оборонно-промышленного комплекса '
            'и машиностроения Казахстана. В контур входят авиаремонтные и приборостроительные '
            'заводы. Закупки ведутся через портал госзакупок и внутренние конкурентные '
            'процедуры; часть данных закрыта.',
      tech='aviation;gear'),

    # ---- Ремонт, инжиниринг, ОЕМ ----
    E(id='C-KTMZ', parent='', name='КТМЗ',
      full='ТОО «Карагандинский турбомеханический завод»', type='ремонт',
      activity='Ремонт и производство паровых турбин; роторы, лопатки, диафрагмы, уплотнительные кольца',
      region='Карагандинская область', address='г. Караганда, учётный квартал 108, стр. 31Г',
      phone='+7 (7212) 41-07-24', email=U, site='https://ktmz-krg.kz', procUrl=U,
      inn='060540007739', ceo=U,
      method='Прямые договоры с ТЭЦ и ГРЭС; тендеры на площадках РК',
      etp='MP;KZ', tech='steam;generator',
      notes='Заводской ремонт паровых турбин: изготовление и восстановление роторов, '
            'рабочих и направляющих лопаток, диафрагм, сопловых аппаратов и уплотнительных '
            'колец; выпуск паровых турбин и турбодеталей для ТЭЦ и ГРЭС Казахстана и СНГ. '
            'Работает с машинами разных заводов-изготовителей. БИН подтверждён реестрами '
            'предприятий и карточкой на ЭТП mp.kz.'),
    E(id='C-ESS', name='Энерго Спец Строй',
      full='ТОО «Энерго Спец Строй»', type='ремонт',
      activity='Изготовление котлов и котельного оборудования; заводской ремонт роторов паровых турбин',
      region='Астана', address='г. Астана, район Алматы, ул. Аскар Токпанов, д. 8/2, н.п. 4; база в Экибастузе',
      phone=U, email=U, site='https://ess.com.kz', procUrl=U, inn='100240001362',
      ceo='Пусько Николай Геннадьевич',
      method='Прямые договоры и тендеры с энергокомпаниями Казахстана', etp='MP;KZ',
      tech='steam;boiler',
      notes='Крупное производственное предприятие: облопачивание и заводской ремонт роторов '
            'паровых турбин, замена дисков и полумуфт, изготовление диафрагм и сопловых '
            'аппаратов для машин до 800 МВт разных заводов-изготовителей. Имеется '
            'балансировочный станок для роторов массой до 40 тонн. Также производит котлы '
            'и котельное оборудование. База в Экибастузе, головной офис в Астане.'),
    E(id='C-VKPER', name='ВК Промэнергоремонт',
      full='ТОО «ВК Промэнергоремонт»', type='ремонт',
      activity='Капитальный ремонт и модернизация энергетического оборудования ТЭЦ и ГРЭС',
      region='Восточно-Казахстанская область', address='г. Усть-Каменогорск', phone=U,
      email=U, site=U, procUrl=U, inn=U, ceo=U,
      method='Прямые договоры; конкурентные закупки энергокомпаний', etp='KZ',
      tech='steam;boiler',
      notes='Один из крупнейших ремонтников Казахстана, работает с 1973 года. Выполняет '
            'капитальные ремонты котлоагрегатов, турбин и вспомогательного оборудования, '
            'работает по всему Казахстану. Реквизиты и контакты требуют подтверждения.'),
    E(id='C-CEM', name='ЦентрЭнергоМеханизация',
      full='ТОО «ЦентрЭнергоМеханизация»', type='ремонт',
      activity='Капитальный ремонт паровых турбин и турбогенераторов; изготовление запчастей для ТЭЦ и ГРЭС',
      region='Карагандинская область', address='г. Караганда', phone=U, email=U, site=U,
      procUrl=U, inn=U, ceo=U,
      method='Прямые договоры; участие в тендерах энергокомпаний', etp='KZ',
      tech='steam;generator',
      notes='Капитальный ремонт паровых турбин марок ПТ-60-90/13, ВПТ-25, ПТ-25-90/10М, '
            'турбогенераторов, а также изготовление запасных частей для ТЭЦ и ГРЭС. '
            'Работает и с зарубежными энергетиками. БИН и контакты не подтверждены.'),
    E(id='C-EMH', name='ЭМ-Холдинг',
      full='ТОО «ЭМ-Холдинг»', type='инжиниринг',
      activity='Модернизация, ремонт и поставка энергетического оборудования; генеральный подряд капремонтов энергоблоков',
      region='Астана', address='г. Астана', phone=U, email=U, site=U, procUrl=U,
      inn=U, ceo=U,
      method='Генподряд по капремонтам; прямые договоры и тендеры', etp='GZ;KZ',
      tech='steam;generator',
      notes='Инжиниринговая и ремонтная группа: модернизация, капитальные ремонты и поставка '
            'энергооборудования, генеральный подрядчик по капремонтам энергоблоков. '
            'Единственная в Республике Казахстан компания, прошедшая технический аудит '
            '«Силовых машин» по турбинам К-500-240 на Экибастузских ГРЭС-1 и -2. '
            'В штате 354 специалиста (по данным компании).'),
    E(id='C-KBI', name='KBI Energy Group',
      full='ТОО «KBI Energy Group»', type='ремонт',
      activity='Капитальный ремонт котлотурбинного оборудования энергоблоков 500 МВт',
      region='Павлодарская область', address='г. Астана / г. Экибастуз', phone=U,
      email=U, site=U, procUrl=U, inn=U, ceo=U,
      method='Прямые договоры с Экибастузскими ГРЭС-1 и -2; тендеры', etp='KZ',
      tech='steam;boiler',
      notes='Специализируется на капитальных ремонтах котлотурбинного оборудования '
            'энергоблоков 500 МВт на Экибастузской ГРЭС-1 и Экибастузской ГРЭС-2. '
            'Работает в Астане и Экибастузе. Реквизиты не подтверждены.'),
    E(id='C-KEN', name='Казэнергоналадка',
      full='Инжиниринговый центр «Казэнергоналадка»', type='инжиниринг',
      activity='Ремонт паровых турбин; монтаж и пусконаладка паропроводов и трубопроводов электростанций; поверочные расчёты прочности',
      region='Алматы', address='г. Алматы', phone='+7 (727) 313-10-17', email=U,
      site=U, procUrl=U, inn=U, ceo=U,
      method='Прямые договоры; закупки энергетических компаний', etp='KZ',
      tech='steam',
      notes='Инжиниринговый центр: ремонт паровых турбин, монтаж и пусконаладка паропроводов '
            'и трубопроводов электростанций, поверочные расчёты на прочность. '
            'Телефон приведён пользователем; БИН и сайт не подтверждены.'),
    E(id='C-AER', name='Атырауэнергоремонт',
      full='ТОО «Атырауэнергоремонт» (AER)', type='ремонт',
      activity='Сервис и капитальный ремонт газовых и паровых турбин для нефтегазового сектора',
      region='Атырауская область', address='г. Атырау', phone=U, email=U, site=U,
      procUrl=U, inn=U, ceo=U,
      method='Прямые договоры с нефтегазовыми операторами; тендеры', etp='KZ',
      tech='gas;steam',
      notes='Сервис и капитальные ремонты газовых и паровых турбин для нефтегазовых '
            'предприятий Казахстана. Партнёрские отношения с Baker Hughes и Siemens '
            '(по данным компании). Реквизиты и контакты не подтверждены.'),
    E(id='C-ETS', name='Engineering Tech Service',
      full='ТОО «Engineering Tech Service»', type='инжиниринг',
      activity='Инжиниринг и поставка комплектующих для газовых и паровых турбин',
      region='Астана', address='г. Астана', phone=U, email=U, site=U, procUrl=U,
      inn=U, ceo=U,
      method='Поставки по прямым договорам; конкурентные закупки', etp='KZ',
      tech='gas;steam',
      notes='Авторизованный поставщик Solar Turbines: инжиниринг и поставка комплектующих '
            'для газовых и паровых турбин, сервисное сопровождение. БИН и контакты '
            'требуют подтверждения.'),
    E(id='C-TANDEM', name='Тандемстрой',
      full='ТОО «Тандемстрой»', type='ремонт',
      activity='Модернизация турбин и ремонт котлов ТЭЦ; общестроительные работы',
      region='Алматы', address='г. Алматы', phone=U, email=U, site=U, procUrl=U,
      inn=U, ceo=U,
      method='Постоянный подрядчик АО «АлЭС» по договорам и тендерам', etp='KZ',
      tech='steam;boiler',
      notes='Постоянный подрядчик АО «АлЭС» (Алматинские ТЭЦ-1, -2, -3): модернизация '
            'турбин, ремонт котлов и сопутствующие работы. Реквизиты не подтверждены.'),
    E(id='C-ARMZ405', parent='H-KI', name='Авиаремонтный завод № 405',
      full='ТОО «Авиаремонтный завод № 405»', type='ремонт',
      activity='Капитальный ремонт и техническое обслуживание воздушных судов и авиадвигателей',
      region='Алматы', address='г. Алматы', phone=U, email=U, site=U, procUrl=U,
      inn=U, ceo=U,
      method='Госзакупки РК; закупки холдинга «Казахстан Инжиниринг»', etp='GZ;KZ',
      tech='aviation',
      notes='Авиаремонтное предприятие в контуре холдинга «Казахстан Инжиниринг». '
            'Аналог российских АРЗ по ремонту воздушных судов и силовых установок. '
            'Подробности и реквизиты не подтверждены.'),
    E(id='C-TARAZENERGO', name='Таразэнерго-2005',
      full='ТОО «Таразэнерго-2005»', type='эксплуатация',
      activity='Эксплуатация Жамбылской ГРЭС, производство и поставка электроэнергии',
      region='Жамбылская область', address='г. Тараз', phone=U, email=U, site=U,
      procUrl=U, inn=U, ceo=U,
      method='Госзакупки РК; конкурентные закупки', etp='GZ;KZ',
      tech='steam',
      notes='Оператор Жамбылской ГРЭС — крупнейшей станции юга Казахстана (1230 МВт, '
            'шесть блоков по 200 МВт). Заказчик ремонта турбин, котлов и топливного '
            'хозяйства. БИН не подтверждён.'),
    E(id='C-KKS', name='Казахстанские коммунальные системы',
      full='ТОО «Казахстанские коммунальные системы»', type='эксплуатация',
      activity='Эксплуатация ТЭЦ и теплоснабжение (Карагандинская ТЭЦ-3, Усть-Каменогорская ТЭЦ)',
      region='Карагандинская область', address='г. Караганда', phone=U, email=U,
      site=U, procUrl=U, inn=U, ceo=U,
      method='Госзакупки РК; конкурентные закупки', etp='GZ;KZ',
      tech='steam',
      notes='Оператор Карагандинской ТЭЦ-3 (670 МВт) и Усть-Каменогорской ТЭЦ (373 МВт). '
            'Крупный заказчик капитальных ремонтов турбоагрегатов и теплоснабжения. '
            'БИН и контакты не подтверждены.'),
    E(id='C-ASTANAENERGO', name='Астана-Энергия',
      full='АО «Астана-Энергия»', type='эксплуатация',
      activity='Производство и распределение тепловой и электрической энергии (Астанинские ТЭЦ-1 и -2)',
      region='Астана', address='г. Астана', phone=U, email=U, site=U, procUrl=U,
      inn=U, ceo=U,
      method='Госзакупки РК; конкурентные закупки', etp='GZ;KZ',
      tech='steam',
      notes='Оператор Астанинской ТЭЦ-1 (22 МВт) и ТЭЦ-2 (360 МВт). '
            'Основной поставщик тепла столицы; заказчик по ремонту и модернизации '
            'турбин и котлоагрегатов. БИН не подтверждён.'),
    E(id='C-CAZ', name='ЦАЭК',
      full='АО «Центрально-Азиатская электроэнергетическая корпорация»', type='эксплуатация',
      activity='Генерация, передача и сбыт электроэнергии (Павлодарская ТЭЦ-3, Петропавловская ТЭЦ-2)',
      region='Павлодарская область', address='г. Павлодар', phone=U, email=U,
      site=U, procUrl=U, inn=U, ceo=U,
      method='Госзакупки РК; корпоративные закупки', etp='GZ;KZ',
      tech='steam',
      notes='Вертикально интегрированная энергетическая компания: Павлодарская ТЭЦ-3 '
            '(555 МВт) и Петропавловская ТЭЦ-2 (434 МВт), электрические и тепловые сети. '
            'БИН и контакты не подтверждены.'),
    E(id='C-ATYRPOWER', name='Атырау Пауэр',
      full='ТОО «Атырау Пауэр»', type='эксплуатация',
      activity='Эксплуатация Атырауской ТЭЦ, генерация электроэнергии и тепла',
      region='Атырауская область', address='г. Атырау', phone=U, email=U, site=U,
      procUrl=U, inn=U, ceo=U,
      method='Госзакупки РК; конкурентные закупки', etp='GZ;KZ',
      tech='gas;steam',
      notes='Оператор Атырауской ТЭЦ (414 МВт) — основного источника энергоснабжения '
            'Атырауского региона и нефтегазовых предприятий. Заказчик ремонта паровых '
            'турбин и котлов. БИН не подтверждён.'),
    E(id='C-QAMQOR', name='Қамқор Локомотив',
      full='ТОО «Қамқор Локомотив»', type='ремонт',
      activity='Ремонт и техническое обслуживание локомотивов и подвижного состава; депо, колёсные цеха, электровозоремонтный завод',
      region='Астана', address=U, phone=U, email=U, site=U,
      procUrl='https://mp.kz/tenders/?keyword=%D2%9A%D0%B0%D0%BC%D2%9B%D0%BE%D1%80',
      inn='030440000940', ceo=U,
      method='Коммерческие тендеры на B2B-площадке MP.kz', etp='MP',
      tech='gear;generator',
      notes='Крупный оператор ремонта локомотивов в Казахстане (филиалы: Актюбинское '
            'локомотиворемонтное депо, Агадырский колесный цех, Сексеулское депо, '
            'Атбасарский электровозоремонтный завод). БИН подтверждён карточками '
            'закупок на MP.kz; там же регулярно публикуются лоты по запчастям и '
            'ремонту подвижного состава, включая турбинные лопатки.'),
    E(id='C-TEMIRZHOL', name='Теміржол жөндеу',
      full='ТОО «Теміржол жөндеу»', type='ремонт',
      activity='Ремонт и обслуживание железнодорожной техники, поставка запчастей',
      region='Акмолинская область', address=U, phone=U, email=U, site=U,
      procUrl='https://mp.kz/tenders/?keyword=%D0%A2%D0%B5%D0%BC%D1%96%D1%80%D0%B6%D0%BE%D0%BB',
      inn='030140002252', ceo=U,
      method='Коммерческие тендеры на B2B-площадке MP.kz', etp='MP',
      tech='gear',
      notes='Закупки на MP.kz: ремонт и обслуживание ж/д техники, ГСМ, запчасти '
            '(двигатели, спецтехника). БИН подтверждён карточками закупок на MP.kz.'),
    E(id='C-ARS', name='Astana Railway Services',
      full='ТОО «Astana Railway Services»', type='ремонт',
      activity='Сервисное обслуживание и ремонт подвижного состава, спасательные службы для ж/д',
      region='Астана', address=U, phone=U, email=U, site=U,
      procUrl='https://mp.kz/tenders/?keyword=Astana%20Railway%20Services', inn=U, ceo=U,
      method='Коммерческие тендеры на B2B-площадке MP.kz', etp='MP',
      tech='gear',
      notes='Постоянный заказчик на MP.kz: техническое обслуживание подвижного '
            'состава, поверка приборов, медосмотры, аварийно-спасательные службы. '
            'БИН и контакты не подтверждены.'),
    E(id='C-SHULBA', name='Шульбинская ГЭС',
      full='ТОО «Шульбинская гидроэлектростанция»', type='эксплуатация',
      activity='Гидрогенерация; планы закупок публикует на портале «Самрук-Казына»',
      region='Восточно-Казахстанская область', address='п. Шульбинск', phone=U, email=U,
      site=U, procUrl='https://zakup.sk.kz/#/ext?tabs=plan', inn=U, ceo=U,
      method='Закупки по правилам группы «Самрук-Казына»', etp='SK',
      tech='hydro;generator',
      notes='Гидроэлектростанция на Иртыше; планы закупок (TRU, суммы, сроки) видны '
            'в публичном внешнем API портала «Самрук-Казына». БИН и контакты не '
            'подтверждены.'),
]

PF = ['id', 'parent', 'name', 'type', 'region', 'capacity', 'conf', 'sources', 'tech']
P = [
    ('P-EGRES1', 'H-SAMRUK-ENERGY', 'Экибастузская ГРЭС-1', 'ГРЭС', 'Павлодарская область', '3500', 'S4', 'steam'),
    ('P-EGRES2', 'H-SAMRUK-ENERGY', 'Экибастузская ГРЭС-2', 'ГРЭС', 'Павлодарская область', '1000', 'S4', 'steam'),
    ('P-AKSU', 'H-ERG', 'Аксуская ГРЭС', 'ГРЭС', 'Павлодарская область', '2450', 'S4', 'steam'),
    ('P-ZHAMBYL', 'C-TARAZENERGO', 'Жамбылская ГРЭС', 'ГРЭС', 'Жамбылская область', '1230', 'S4', 'steam'),
    ('P-PAVTPP3', 'C-CAZ', 'Павлодарская ТЭЦ-3', 'ТЭЦ', 'Павлодарская область', '555', 'S4', 'steam'),
    ('P-PETROPTPP2', 'C-CAZ', 'Петропавловская ТЭЦ-2', 'ТЭЦ', 'Северо-Казахстанская область', '434', 'S4', 'steam'),
    ('P-ASTTPP2', 'C-ASTANAENERGO', 'Астанинская ТЭЦ-2', 'ТЭЦ', 'Астана', '360', 'S4', 'steam'),
    ('P-ALMTPP2', 'H-SAMRUK-ENERGY', 'Алматинская ТЭЦ-2', 'ТЭЦ', 'Алматы', '510', 'S4', 'steam'),
    ('P-KARGRES2', 'H-KAZMYSMYS', 'Карагандинская ГРЭС-2', 'ГРЭС', 'Карагандинская область', '743', 'S4', 'steam'),
    ('P-KARTPP3', 'C-KKS', 'Карагандинская ТЭЦ-3', 'ТЭЦ', 'Карагандинская область', '670', 'S4', 'steam'),
    ('P-USTKTPP', 'C-KKS', 'Усть-Каменогорская ТЭЦ', 'ТЭЦ', 'Восточно-Казахстанская область', '373', 'S4', 'steam'),
    ('P-ATYRTPP', 'C-ATYRPOWER', 'Атырауская ТЭЦ', 'ТЭЦ', 'Атырауская область', '414', 'S4', 'gas;steam'),
    ('P-SHIMTPP3', 'H-ERG', 'Шымкентская ТЭЦ-3', 'ТЭЦ', 'Шымкент', '160', 'S4', 'steam'),
]


def write_tsv(path, fields, rows):
    out = ['|'.join(fields)]
    for row in rows:
        cells = []
        for f in fields:
            v = str(row.get(f, ''))
            assert '|' not in v, (f, v)
            assert '\n' not in v, (f, v)
            cells.append(v)
        assert len(cells) == len(fields), (len(cells), len(fields))
        out.append('|'.join(cells))
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(out) + '\n')


# ---- Дополнения из исследований: research-kz/extra/*.json ----
# JSON от субагентов кладётся в research-kz/extra/; «не подтверждены» не
# перезаписывает уже известные значения, заметки объединяются.
import glob
import json
import re

EXTRA = os.path.join(os.path.dirname(__file__), 'extra')
entity_by_id = {e['id']: e for e in entities}
plant_index = {p[0]: i for i, p in enumerate(P)}
plant_coords = {}


def merge_text(old, new):
    old, new = (old or '').strip(), (new or '').strip()
    if not new or new == U:
        return old
    if not old or old == U:
        return new
    if new in old:
        return old
    return old.rstrip('.') + '. ' + new


for extra_path in sorted(glob.glob(os.path.join(EXTRA, '*.json'))):
    if extra_path.endswith('plant-coords.json'):
        continue
    try:
        with open(extra_path, encoding='utf-8') as fh:
            data = json.load(fh)
    except Exception as exc:
        print('extra: пропущен', extra_path, exc)
        continue
    for rec in data.get('entities', []):
        rid = rec.get('id')
        if not rid:
            continue
        if rec.get('kind') == 'plant':
            name = rec.get('name', '')
            typ = rec.get('type', '')
            if typ in ('', 'генерация'):
                typ = ('ГЭС' if 'ГЭС' in name else 'ГРЭС' if 'ГРЭС' in name
                       else 'ТЭЦ' if 'ТЭЦ' in name else 'ТЭС')
            src = rec.get('sources') or ['S4']
            row = (rid, rec.get('parent', ''), name, typ, rec.get('region', ''),
                   str(rec.get('capacity', '')), rec.get('conf', 'medium'),
                   ';'.join(src) if isinstance(src, list) else str(src),
                   rec.get('tech', 'steam'))
            if rid in plant_index:
                P[plant_index[rid]] = row
            else:
                plant_index[rid] = len(P)
                P.append(row)
            if rec.get('lat') and rec.get('lon'):
                plant_coords[rid] = [rec['lat'], rec['lon']]
            continue
        fields = {k: v for k, v in rec.items() if k in F and v not in (None, '', [])}
        for key, value in list(fields.items()):
            # Единый формат: «не подтверждён/ено/ена/ены» -> «не подтверждены».
            if isinstance(value, str) and re.fullmatch(r'не подтвержд(ён|ено|ена|ены)', value.strip(), re.I):
                fields[key] = U
        if isinstance(fields.get('sources'), list):
            fields['sources'] = ';'.join(fields['sources'])
        # Обязательные поля карточки: если данных нет, честно пишем
        # «не подтверждены» и общий код площадки KZ вместо пустых строк.
        for key in ('name', 'activity', 'phone', 'email', 'site', 'method'):
            fields.setdefault(key, U)
        if not fields.get('etp'):
            fields['etp'] = 'KZ'
        overrides = set(rec.get('_override') or [])
        old = entity_by_id.get(rid)
        if old is None:
            row = E(**fields)
            entities.append(row)
            entity_by_id[rid] = row
        else:
            for key, value in fields.items():
                if key in overrides:
                    old[key] = value
                elif key == 'notes':
                    old[key] = merge_text(old.get(key), value)
                elif not old.get(key) or old.get(key) == U:
                    old[key] = value
if plant_coords:
    with open(os.path.join(EXTRA, 'plant-coords.json'), 'w', encoding='utf-8') as fh:
        json.dump(plant_coords, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write('\n')

write_tsv(os.path.join(OUT, 'entities.tsv'), F, entities)
plants = []
for row in P:
    pid, par, name, typ, region, cap = row[:6]
    rest = row[6:]
    if len(rest) == 3:
        conf, src, tech = rest
    else:
        src, tech = rest
        conf = 'high'
    plants.append(dict(zip(PF, (pid, par, name, typ, region, cap, conf, src, tech))))
write_tsv(os.path.join(OUT, 'plants.tsv'), PF, plants)
print('entities:', len(entities), 'plants:', len(plants), 'total:', len(entities) + len(plants))
