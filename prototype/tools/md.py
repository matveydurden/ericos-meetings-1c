"""Помощники для генерации XML-выгрузки объектов 1С (формат 2.21, платформа 8.5).

Формат скопирован с объектов эталонной выгрузки УНФ (.ref/unf). UUID объектов
вычисляются детерминированно из имени (uuid5), чтобы повторная генерация
не меняла идентификаторы и не ломала данные в базе.
"""
import os
import uuid
from xml.sax.saxutils import escape

NS_MD = ('xmlns="http://v8.1c.ru/8.3/MDClasses" xmlns:app="http://v8.1c.ru/8.2/managed-application/core" '
         'xmlns:cfg="http://v8.1c.ru/8.1/data/enterprise/current-config" xmlns:cmi="http://v8.1c.ru/8.2/managed-application/cmi" '
         'xmlns:ent="http://v8.1c.ru/8.1/data/enterprise" xmlns:lf="http://v8.1c.ru/8.2/managed-application/logform" '
         'xmlns:pal="http://v8.1c.ru/8.1/data/ui/colors/palette" xmlns:style="http://v8.1c.ru/8.1/data/ui/style" '
         'xmlns:sys="http://v8.1c.ru/8.1/data/ui/fonts/system" xmlns:v8="http://v8.1c.ru/8.1/data/core" '
         'xmlns:v8ui="http://v8.1c.ru/8.1/data/ui" xmlns:web="http://v8.1c.ru/8.1/data/ui/colors/web" '
         'xmlns:win="http://v8.1c.ru/8.1/data/ui/colors/windows" xmlns:xen="http://v8.1c.ru/8.3/xcf/enums" '
         'xmlns:xpr="http://v8.1c.ru/8.3/xcf/predef" xmlns:xr="http://v8.1c.ru/8.3/xcf/readable" '
         'xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version="2.21"')

NS_FORM = ('xmlns="http://v8.1c.ru/8.3/xcf/logform" xmlns:app="http://v8.1c.ru/8.2/managed-application/core" '
           'xmlns:cfg="http://v8.1c.ru/8.1/data/enterprise/current-config" xmlns:dcscor="http://v8.1c.ru/8.1/data-composition-system/core" '
           'xmlns:dcssch="http://v8.1c.ru/8.1/data-composition-system/schema" xmlns:dcsset="http://v8.1c.ru/8.1/data-composition-system/settings" '
           'xmlns:ent="http://v8.1c.ru/8.1/data/enterprise" xmlns:lf="http://v8.1c.ru/8.2/managed-application/logform" '
           'xmlns:pal="http://v8.1c.ru/8.1/data/ui/colors/palette" xmlns:style="http://v8.1c.ru/8.1/data/ui/style" '
           'xmlns:sys="http://v8.1c.ru/8.1/data/ui/fonts/system" xmlns:v8="http://v8.1c.ru/8.1/data/core" '
           'xmlns:v8ui="http://v8.1c.ru/8.1/data/ui" xmlns:web="http://v8.1c.ru/8.1/data/ui/colors/web" '
           'xmlns:win="http://v8.1c.ru/8.1/data/ui/colors/windows" xmlns:xr="http://v8.1c.ru/8.3/xcf/readable" '
           'xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version="2.21"')

SEED = uuid.UUID('6f1c1d1e-5a5e-4c3b-9d1a-000000000001')


def uid(*parts):
    """Стабильный UUID по имени."""
    return str(uuid.uuid5(SEED, '/'.join(parts)))


def x(s):
    return escape(str(s))


def syn(text, indent):
    t = '\t' * indent
    if not text:
        return f'{t}<Synonym/>'
    return (f'{t}<Synonym>\n{t}\t<v8:item>\n{t}\t\t<v8:lang>ru</v8:lang>\n'
            f'{t}\t\t<v8:content>{x(text)}</v8:content>\n{t}\t</v8:item>\n{t}</Synonym>')


def loc(tag, text, indent):
    """Локализуемая строка (Title, ToolTip и т.п.)."""
    t = '\t' * indent
    if not text:
        return f'{t}<{tag}/>'
    return (f'{t}<{tag}>\n{t}\t<v8:item>\n{t}\t\t<v8:lang>ru</v8:lang>\n'
            f'{t}\t\t<v8:content>{x(text)}</v8:content>\n{t}\t</v8:item>\n{t}</{tag}>')


def type_xml(tp, indent):
    """Описание типа. tp: 'string:150', 'string:0', 'number:4,0', 'boolean',
    'datetime', 'date', 'uuid', 'cfg:CatalogRef.X' или список таких строк."""
    t = '\t' * indent
    items = tp if isinstance(tp, list) else [tp]
    out = [f'{t}<Type>']
    quals = []
    for it in items:
        if it.startswith('string'):
            ln = it.split(':')[1] if ':' in it else '0'
            out.append(f'{t}\t<v8:Type>xs:string</v8:Type>')
            quals.append(f'{t}\t<v8:StringQualifiers>\n{t}\t\t<v8:Length>{ln}</v8:Length>\n'
                         f'{t}\t\t<v8:AllowedLength>Variable</v8:AllowedLength>\n{t}\t</v8:StringQualifiers>')
        elif it.startswith('number'):
            d, f = (it.split(':')[1].split(',') + ['0'])[:2]
            out.append(f'{t}\t<v8:Type>xs:decimal</v8:Type>')
            quals.append(f'{t}\t<v8:NumberQualifiers>\n{t}\t\t<v8:Digits>{d}</v8:Digits>\n'
                         f'{t}\t\t<v8:FractionDigits>{f}</v8:FractionDigits>\n'
                         f'{t}\t\t<v8:AllowedSign>Any</v8:AllowedSign>\n{t}\t</v8:NumberQualifiers>')
        elif it == 'boolean':
            out.append(f'{t}\t<v8:Type>xs:boolean</v8:Type>')
        elif it in ('datetime', 'date'):
            out.append(f'{t}\t<v8:Type>xs:dateTime</v8:Type>')
            fr = 'DateTime' if it == 'datetime' else 'Date'
            quals.append(f'{t}\t<v8:DateQualifiers>\n{t}\t\t<v8:DateFractions>{fr}</v8:DateFractions>\n{t}\t</v8:DateQualifiers>')
        elif it == 'uuid':
            out.append(f'{t}\t<v8:Type>v8:UUID</v8:Type>')
        else:
            out.append(f'{t}\t<v8:Type>{it}</v8:Type>')
    out += quals
    out.append(f'{t}</Type>')
    return '\n'.join(out)


def generated_types(owner_path, kind_name, cats, indent=2):
    """Блок InternalInfo с GeneratedType. cats: список (Префикс, category)."""
    t = '\t' * indent
    out = [f'{t}<InternalInfo>']
    for prefix, cat in cats:
        out.append(f'{t}\t<xr:GeneratedType name="{prefix}.{kind_name}" category="{cat}">')
        out.append(f'{t}\t\t<xr:TypeId>{uid(owner_path, prefix, "type")}</xr:TypeId>')
        out.append(f'{t}\t\t<xr:ValueId>{uid(owner_path, prefix, "value")}</xr:ValueId>')
        out.append(f'{t}\t</xr:GeneratedType>')
    out.append(f'{t}</InternalInfo>')
    return '\n'.join(out)


def attribute(owner_path, tag, name, title, tp, indent=3, fill_check=False, extra='', use_for_item=False, ts=False):
    """Реквизит / измерение / ресурс / реквизит ТЧ."""
    t = '\t' * indent
    p = t + '\t\t'
    lines = [f'{t}<{tag} uuid="{uid(owner_path, tag, name)}">', f'{t}\t<Properties>',
             f'{p}<Name>{name}</Name>', syn(title, indent + 2), f'{p}<Comment/>',
             type_xml(tp, indent + 2),
             f'{p}<PasswordMode>false</PasswordMode>', f'{p}<Format/>', f'{p}<EditFormat/>', f'{p}<ToolTip/>',
             f'{p}<MarkNegatives>false</MarkNegatives>', f'{p}<Mask/>',
             f'{p}<MultiLine>{"true" if tp == "string:0" else "false"}</MultiLine>',
             f'{p}<ExtendedEdit>{"true" if tp == "string:0" else "false"}</ExtendedEdit>',
             f'{p}<MinValue xsi:nil="true"/>', f'{p}<MaxValue xsi:nil="true"/>',
             *([] if ts else [f'{p}<FillFromFillingValue>false</FillFromFillingValue>', f'{p}<FillValue xsi:nil="true"/>']),
             f'{p}<FillChecking>{"ShowError" if fill_check else "DontCheck"}</FillChecking>',
             f'{p}<ChoiceFoldersAndItems>Items</ChoiceFoldersAndItems>', f'{p}<ChoiceParameterLinks/>',
             f'{p}<ChoiceParameters/>', f'{p}<QuickChoice>Auto</QuickChoice>', f'{p}<CreateOnInput>Auto</CreateOnInput>',
             f'{p}<ChoiceForm/>', f'{p}<LinkByType/>', f'{p}<ChoiceHistoryOnInput>Auto</ChoiceHistoryOnInput>']
    if use_for_item:
        lines.append(f'{p}<Use>ForItem</Use>')
    if extra:
        lines.append(extra)
    lines += [f'{p}<Indexing>DontIndex</Indexing>', f'{p}<FullTextSearch>Use</FullTextSearch>',
              f'{p}<DataHistory>Use</DataHistory>', f'{t}\t</Properties>', f'{t}</{tag}>']
    return '\n'.join(lines)


def md_file(body):
    return f'﻿<?xml version="1.0" encoding="UTF-8"?>\n<MetaDataObject {NS_MD}>\n{body}\n</MetaDataObject>'


def write(root, rel, text):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not text.startswith('﻿'):
        text = '﻿' + text
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text.replace('\r\n', '\n'))


# Идентификаторы объектов УНФ 3.0.13.251, которые расширение заимствует
UNF_LANG_UUID = 'af1b61ff-d1b9-4053-ad85-8259b6626adc'
UNF_USERS_UUID = 'fa1ef4b3-fc76-4b08-bb66-d89a7a1b66b1'
UNF_USERS_TYPES = [
    ('CatalogObject', 'Object', 'cb0e4f3d-1cab-4051-b9fa-eba74c1de0e4', '146c470b-ab02-4811-bc27-f84590bac7e0'),
    ('CatalogRef', 'Ref', 'a0c73d8d-dbc6-4ea9-ba05-d0ea3681cda2', '88bb3889-4f15-42d1-950d-647075f66b2a'),
    ('CatalogSelection', 'Selection', 'a8322679-2510-471f-a36f-a2d1f3a2e75a', '394a948a-e36b-46a8-af49-dfccfb5ad5a2'),
    ('CatalogList', 'List', '2a2bf68d-8f65-48e2-9082-a04a7556ae9b', 'ba966143-4355-43be-a8b4-0924b9fe40e8'),
    ('CatalogManager', 'Manager', '15d2bd9c-eb38-45de-a7a6-ed72f3412411', 'ad92e6df-32ba-455b-a4a4-8522ad6b04d9'),
]


def fixed_types(kind_name, types, indent=2):
    t = '\t' * indent
    out = [f'{t}<InternalInfo>']
    for prefix, cat, tid, vid in types:
        out += [f'{t}\t<xr:GeneratedType name="{prefix}.{kind_name}" category="{cat}">',
                f'{t}\t\t<xr:TypeId>{tid}</xr:TypeId>', f'{t}\t\t<xr:ValueId>{vid}</xr:ValueId>',
                f'{t}\t</xr:GeneratedType>']
    out.append(f'{t}</InternalInfo>')
    return '\n'.join(out)
