"""Генератор XML-описаний объектов расширения «ВнутренниеСовещания».

Генерирует только метаданные (*.xml, Form.xml, Rights.xml). Код модулей (*.bsl)
пишется руками прямо в src/ext и генератором не трогается.

Запуск: python3 tools/gen_ext.py   (пишет в src/ext)
"""
import os
import sys
from md import (md_file, write, uid, syn, loc, type_xml, generated_types, fixed_types, attribute, x,
                NS_FORM, UNF_LANG_UUID, UNF_USERS_UUID, UNF_USERS_TYPES)

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'src', 'ext')
EXT = 'ВнутренниеСовещания'
P = 'ВС_'

USERS = 'cfg:CatalogRef.Пользователи'
RES = f'cfg:CatalogRef.{P}РесурсыВстреч'
MEETING = f'cfg:DocumentRef.{P}Совещание'
E_KIND = f'cfg:EnumRef.{P}ВидыРесурсов'
E_ANSWER = f'cfg:EnumRef.{P}СтатусыОтвета'
E_STATUS = f'cfg:EnumRef.{P}СтатусыСовещания'

children = {k: [] for k in ['Language', 'Role', 'CommonModule', 'Subsystem', 'Catalog', 'Document',
                            'Enum', 'InformationRegister', 'DataProcessor']}


# ---------------------------------------------------------------- заимствованные объекты
def adopted():
    write(ROOT, 'Languages/Русский.xml', md_file(f'''\t<Language uuid="{uid('ext', 'lang')}">
\t\t<Properties>
\t\t\t<ObjectBelonging>Adopted</ObjectBelonging>
\t\t\t<Name>Русский</Name>
\t\t\t<Comment/>
\t\t\t<ExtendedConfigurationObject>{UNF_LANG_UUID}</ExtendedConfigurationObject>
\t\t\t<LanguageCode>ru</LanguageCode>
\t\t</Properties>
\t</Language>'''))
    children['Language'].append('Русский')
    write(ROOT, 'Catalogs/Пользователи.xml', md_file(f'''\t<Catalog uuid="{uid('ext', 'users')}">
{fixed_types('Пользователи', UNF_USERS_TYPES)}
\t\t<Properties>
\t\t\t<ObjectBelonging>Adopted</ObjectBelonging>
\t\t\t<Name>Пользователи</Name>
\t\t\t<Comment/>
\t\t\t<ExtendedConfigurationObject>{UNF_USERS_UUID}</ExtendedConfigurationObject>
\t\t</Properties>
\t\t<ChildObjects/>
\t</Catalog>'''))
    children['Catalog'].append('Пользователи')


# ---------------------------------------------------------------- перечисления
def enum(name, title, values):
    path = f'Enum/{name}'
    gt = generated_types(path, name, [('EnumRef', 'Ref'), ('EnumManager', 'Manager'), ('EnumList', 'List')])
    vals = '\n'.join(f'''\t\t\t<EnumValue uuid="{uid(path, v)}">
\t\t\t\t<Properties>
\t\t\t\t\t<Name>{v}</Name>
{syn(t, 5)}
\t\t\t\t\t<Comment/>
\t\t\t\t\t<Color>auto</Color>
\t\t\t\t</Properties>
\t\t\t</EnumValue>''' for v, t in values)
    write(ROOT, f'Enums/{name}.xml', md_file(f'''\t<Enum uuid="{uid(path)}">
{gt}
\t\t<Properties>
\t\t\t<Name>{name}</Name>
{syn(title, 3)}
\t\t\t<Comment/>
\t\t\t<UseStandardCommands>false</UseStandardCommands>
\t\t\t<Characteristics/>
\t\t\t<QuickChoice>true</QuickChoice>
\t\t\t<ChoiceMode>BothWays</ChoiceMode>
\t\t\t<ChoiceHistoryOnInput>Auto</ChoiceHistoryOnInput>
\t\t</Properties>
\t\t<ChildObjects>
{vals}
\t\t</ChildObjects>
\t</Enum>'''))
    children['Enum'].append(name)


# ---------------------------------------------------------------- справочник
def catalog(name, title, attrs, list_title):
    path = f'Catalog/{name}'
    gt = generated_types(path, name, [('CatalogObject', 'Object'), ('CatalogRef', 'Ref'),
                                      ('CatalogSelection', 'Selection'), ('CatalogList', 'List'),
                                      ('CatalogManager', 'Manager')])
    a = '\n'.join(attribute(path, 'Attribute', n, t, tp, use_for_item=True) for n, t, tp in attrs)
    write(ROOT, f'Catalogs/{name}.xml', md_file(f'''\t<Catalog uuid="{uid(path)}">
{gt}
\t\t<Properties>
\t\t\t<Name>{name}</Name>
{syn(title, 3)}
\t\t\t<Comment/>
\t\t\t<Hierarchical>false</Hierarchical>
\t\t\t<UseStandardCommands>true</UseStandardCommands>
\t\t\t<Owners/>
\t\t\t<CodeLength>9</CodeLength>
\t\t\t<DescriptionLength>100</DescriptionLength>
\t\t\t<CodeType>String</CodeType>
\t\t\t<CodeAllowedLength>Variable</CodeAllowedLength>
\t\t\t<CodeSeries>WholeCatalog</CodeSeries>
\t\t\t<CheckUnique>true</CheckUnique>
\t\t\t<Autonumbering>true</Autonumbering>
\t\t\t<DefaultPresentation>AsDescription</DefaultPresentation>
\t\t\t<InputByString>
\t\t\t\t<xr:Field>Catalog.{name}.StandardAttribute.Description</xr:Field>
\t\t\t</InputByString>
\t\t\t<EditType>InDialog</EditType>
\t\t\t<DataLockControlMode>Managed</DataLockControlMode>
\t\t\t<FullTextSearch>Use</FullTextSearch>
{loc('ListPresentation', list_title, 3)}
\t\t</Properties>
\t\t<ChildObjects>
{a}
\t\t</ChildObjects>
\t</Catalog>'''))
    children['Catalog'].append(name)


# ---------------------------------------------------------------- регистр сведений
def inforeg(name, title, dims, resources):
    path = f'InformationRegister/{name}'
    gt = generated_types(path, name, [('InformationRegisterRecord', 'Record'), ('InformationRegisterManager', 'Manager'),
                                      ('InformationRegisterSelection', 'Selection'), ('InformationRegisterList', 'List'),
                                      ('InformationRegisterRecordSet', 'RecordSet'), ('InformationRegisterRecordKey', 'RecordKey'),
                                      ('InformationRegisterRecordManager', 'RecordManager')])
    d_extra = ('\t\t\t\t\t<Master>false</Master>\n\t\t\t\t\t<MainFilter>true</MainFilter>\n'
               '\t\t\t\t\t<DenyIncompleteValues>false</DenyIncompleteValues>')
    items = [attribute(path, 'Resource', n, t, tp) for n, t, tp in resources]
    items += [attribute(path, 'Dimension', n, t, tp, extra=d_extra) for n, t, tp in dims]
    write(ROOT, f'InformationRegisters/{name}.xml', md_file(f'''\t<InformationRegister uuid="{uid(path)}">
{gt}
\t\t<Properties>
\t\t\t<Name>{name}</Name>
{syn(title, 3)}
\t\t\t<Comment/>
\t\t\t<UseStandardCommands>true</UseStandardCommands>
\t\t\t<EditType>InDialog</EditType>
\t\t\t<InformationRegisterPeriodicity>Nonperiodical</InformationRegisterPeriodicity>
\t\t\t<WriteMode>RecorderSubordinate</WriteMode>
\t\t\t<MainFilterOnPeriod>false</MainFilterOnPeriod>
\t\t\t<DataLockControlMode>Managed</DataLockControlMode>
\t\t\t<FullTextSearch>DontUse</FullTextSearch>
\t\t</Properties>
\t\t<ChildObjects>
{chr(10).join(items)}
\t\t</ChildObjects>
\t</InformationRegister>'''))
    children['InformationRegister'].append(name)


# ---------------------------------------------------------------- документ
def tabular(owner, doc, name, title, attrs):
    path = f'{owner}/TS/{name}'
    gt = generated_types(path, f'{doc}.{name}', [('DocumentTabularSection', 'TabularSection'),
                                                 ('DocumentTabularSectionRow', 'TabularSectionRow')], indent=4)
    a = '\n'.join(attribute(path, 'Attribute', n, t, tp, indent=5, fill_check=fc, ts=True) for n, t, tp, fc in attrs)
    return f'''\t\t\t<TabularSection uuid="{uid(path)}">
{gt}
\t\t\t\t<Properties>
\t\t\t\t\t<Name>{name}</Name>
{syn(title, 5)}
\t\t\t\t\t<Comment/>
\t\t\t\t\t<ToolTip/>
\t\t\t\t\t<FillChecking>DontCheck</FillChecking>
\t\t\t\t\t<LineNumberLength>5</LineNumberLength>
\t\t\t\t</Properties>
\t\t\t\t<ChildObjects>
{a}
\t\t\t\t</ChildObjects>
\t\t\t</TabularSection>'''


def doc_command(owner, doc, name, title, tooltip, group='FormCommandBarImportant'):
    return f'''\t\t\t<Command uuid="{uid(owner, 'cmd', name)}">
\t\t\t\t<Properties>
\t\t\t\t\t<Name>{name}</Name>
{syn(title, 5)}
\t\t\t\t\t<Comment/>
\t\t\t\t\t<Group>{group}</Group>
\t\t\t\t\t<CommandParameterType>
\t\t\t\t\t\t<v8:Type>{MEETING}</v8:Type>
\t\t\t\t\t</CommandParameterType>
\t\t\t\t\t<ParameterUseMode>Single</ParameterUseMode>
\t\t\t\t\t<ModifiesData>true</ModifiesData>
\t\t\t\t\t<Representation>Auto</Representation>
{loc('ToolTip', tooltip, 5)}
\t\t\t\t\t<Picture/>
\t\t\t\t\t<Shortcut/>
\t\t\t\t\t<OnMainServerUnavalableBehavior>Auto</OnMainServerUnavalableBehavior>
\t\t\t\t</Properties>
\t\t\t</Command>'''


def document():
    name = f'{P}Совещание'
    path = f'Document/{name}'
    gt = generated_types(path, name, [('DocumentObject', 'Object'), ('DocumentRef', 'Ref'),
                                      ('DocumentSelection', 'Selection'), ('DocumentList', 'List'),
                                      ('DocumentManager', 'Manager')])
    attrs = [('Тема', 'Тема', 'string:150', True), ('Организатор', 'Организатор', USERS, True),
             ('Начало', 'Начало', 'datetime', True), ('Окончание', 'Окончание', 'datetime', True),
             ('Статус', 'Статус', E_STATUS, False), ('Повестка', 'Повестка', 'string:0', False),
             ('Комментарий', 'Комментарий к переносу или отмене', 'string:0', False)]
    a = '\n'.join(attribute(path, 'Attribute', n, t, tp, fill_check=fc) for n, t, tp, fc in attrs)
    ts = tabular(path, name, 'Участники', 'Участники', [
        ('Пользователь', 'Участник', USERS, True), ('Обязательный', 'Обязательный', 'boolean', False),
        ('СтатусОтвета', 'Ответ', E_ANSWER, False), ('ПричинаОтказа', 'Причина отказа', 'string:0', False),
        ('ДатаОтвета', 'Дата ответа', 'datetime', False)])
    ts += '\n' + tabular(path, name, 'Ресурсы', 'Переговорные и Zoom', [('Ресурс', 'Ресурс', RES, True)])
    cmds = '\n'.join(doc_command(path, name, *c) for c in [
        ('ПроверитьЗанятость', 'Проверить занятость', 'Показать, у кого из участников есть другие совещания в это время'),
        ('Отменить', 'Отменить совещание', 'Отменить совещание и снять брони ресурсов'),
        ('Состоялось', 'Состоялось', 'Отметить, что совещание состоялось'),
        ('НеСостоялось', 'Не состоялось', 'Отметить, что совещание не состоялось')])
    write(ROOT, f'Documents/{name}.xml', md_file(f'''\t<Document uuid="{uid(path)}">
{gt}
\t\t<Properties>
\t\t\t<Name>{name}</Name>
{syn('Совещание', 3)}
\t\t\t<Comment/>
\t\t\t<UseStandardCommands>true</UseStandardCommands>
\t\t\t<Numerator/>
\t\t\t<NumberType>String</NumberType>
\t\t\t<NumberLength>9</NumberLength>
\t\t\t<NumberAllowedLength>Variable</NumberAllowedLength>
\t\t\t<NumberPeriodicity>Nonperiodical</NumberPeriodicity>
\t\t\t<CheckUnique>true</CheckUnique>
\t\t\t<Autonumbering>true</Autonumbering>
\t\t\t<Characteristics/>
\t\t\t<BasedOn/>
\t\t\t<InputByString>
\t\t\t\t<xr:Field>Document.{name}.StandardAttribute.Number</xr:Field>
\t\t\t</InputByString>
\t\t\t<CreateOnInput>Use</CreateOnInput>
\t\t\t<Posting>Allow</Posting>
\t\t\t<RealTimePosting>Deny</RealTimePosting>
\t\t\t<RegisterRecordsDeletion>AutoDeleteOnUnpost</RegisterRecordsDeletion>
\t\t\t<RegisterRecordsWritingOnPost>WriteSelected</RegisterRecordsWritingOnPost>
\t\t\t<SequenceFilling>AutoFill</SequenceFilling>
\t\t\t<RegisterRecords>
\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">InformationRegister.{P}БроньРесурсов</xr:Item>
\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">InformationRegister.{P}ЗанятостьУчастников</xr:Item>
\t\t\t</RegisterRecords>
\t\t\t<PostInPrivilegedMode>true</PostInPrivilegedMode>
\t\t\t<UnpostInPrivilegedMode>true</UnpostInPrivilegedMode>
\t\t\t<DataLockControlMode>Managed</DataLockControlMode>
\t\t\t<FullTextSearch>Use</FullTextSearch>
{loc('ListPresentation', 'Совещания', 3)}
\t\t</Properties>
\t\t<ChildObjects>
{a}
{ts}
{cmds}
\t\t</ChildObjects>
\t</Document>'''))
    children['Document'].append(name)


# ---------------------------------------------------------------- общие модули
def common_module(name, server=True, client=False, server_call=False, glob=False, privileged=False):
    path = f'CommonModule/{name}'
    b = lambda v: 'true' if v else 'false'
    write(ROOT, f'CommonModules/{name}.xml', md_file(f'''\t<CommonModule uuid="{uid(path)}">
\t\t<Properties>
\t\t\t<Name>{name}</Name>
\t\t\t<Synonym/>
\t\t\t<Comment/>
\t\t\t<Global>{b(glob)}</Global>
\t\t\t<ClientManagedApplication>{b(client)}</ClientManagedApplication>
\t\t\t<Server>{b(server)}</Server>
\t\t\t<ExternalConnection>false</ExternalConnection>
\t\t\t<ClientOrdinaryApplication>{b(client)}</ClientOrdinaryApplication>
\t\t\t<ServerCall>{b(server_call)}</ServerCall>
\t\t\t<Privileged>{b(privileged)}</Privileged>
\t\t\t<ReturnValuesReuse>DontUse</ReturnValuesReuse>
\t\t</Properties>
\t</CommonModule>'''))
    children['CommonModule'].append(name)


# ---------------------------------------------------------------- формы
class Form:
    """Мини-построитель управляемой формы (формат Form.xml как в эталоне УНФ)."""

    def __init__(self, title):
        self.title = title
        self.next_id = 1
        self.attr_id = 1
        self.attrs = []
        self.cmds = []
        self.events = []

    def nid(self):
        self.next_id += 1
        return self.next_id

    def _tail(self, name, t):
        return (f'{t}\t<ContextMenu name="{name}КонтекстноеМеню" id="{self.nid()}"/>\n'
                f'{t}\t<ExtendedTooltip name="{name}РасширеннаяПодсказка" id="{self.nid()}"/>')

    def input(self, name, path, title=None, ro=False, ind=2, events=None, extra='', width=None):
        t = '\t' * ind
        s = f'{t}<InputField name="{name}" id="{self.nid()}">\n{t}\t<DataPath>{path}</DataPath>\n'
        if ro:
            s += f'{t}\t<ReadOnly>true</ReadOnly>\n'
        if title:
            s += loc('Title', title, ind + 1) + '\n'
        if width:
            s += f'{t}\t<Width>{width}</Width>\n'
        if extra:
            s += extra + '\n'
        s += self._tail(name, t)
        s += self._events(events, ind + 1)
        return s + f'\n{t}</InputField>'

    def checkbox(self, name, path, title=None, ind=2):
        t = '\t' * ind
        s = f'{t}<CheckBoxField name="{name}" id="{self.nid()}">\n{t}\t<DataPath>{path}</DataPath>\n'
        if title:
            s += loc('Title', title, ind + 1) + '\n'
        s += f'{t}\t<CheckBoxType>Auto</CheckBoxType>\n' + self._tail(name, t)
        return s + f'\n{t}</CheckBoxField>'

    def label(self, name, path, ind=2, bold=False):
        t = '\t' * ind
        s = f'{t}<LabelField name="{name}" id="{self.nid()}">\n{t}\t<DataPath>{path}</DataPath>\n'
        s += f'{t}\t<TitleLocation>None</TitleLocation>\n'
        if bold:
            s += f'{t}\t<Font ref="style:LargeTextFont" kind="StyleItem"/>\n'
        s += self._tail(name, t)
        return s + f'\n{t}</LabelField>'

    def button(self, name, cmd, ind=2, default=False):
        t = '\t' * ind
        s = f'{t}<Button name="{name}" id="{self.nid()}">\n{t}\t<Type>UsualButton</Type>\n'
        if default:
            s += f'{t}\t<DefaultButton>true</DefaultButton>\n'
        s += (f'{t}\t<CommandName>Form.Command.{cmd}</CommandName>\n'
              f'{t}\t<ExtendedTooltip name="{name}РасширеннаяПодсказка" id="{self.nid()}"/>\n{t}</Button>')
        return s

    def group(self, name, items, ind=2, horizontal=True, title=None):
        t = '\t' * ind
        s = f'{t}<UsualGroup name="{name}" id="{self.nid()}">\n'
        if title:
            s += loc('Title', title, ind + 1) + '\n'
        s += (f'{t}\t<Group>{"AlwaysHorizontal" if horizontal else "Vertical"}</Group>\n'
              f'{t}\t<Representation>{"NormalSeparation" if title else "None"}</Representation>\n'
              f'{t}\t<ShowTitle>{"true" if title else "false"}</ShowTitle>\n'
              f'{t}\t<ExtendedTooltip name="{name}РасширеннаяПодсказка" id="{self.nid()}"/>\n'
              f'{t}\t<ChildItems>\n' + '\n'.join(items(ind + 2)) + f'\n{t}\t</ChildItems>\n{t}</UsualGroup>')
        return s

    def table(self, name, path, columns, ind=2, buttons=(), ro=False, events=None, std_buttons=False, height=None, width=None):
        """columns: список (имяЭлемента, путь, только_чтение)."""
        t = '\t' * ind
        s = f'{t}<Table name="{name}" id="{self.nid()}">\n{t}\t<Representation>List</Representation>\n'
        if ro:
            s += f'{t}\t<ReadOnly>true</ReadOnly>\n'
        if width:
            s += f'{t}\t<Width>{width}</Width>\n'
        if height:
            s += f'{t}\t<HeightInTableRows>{height}</HeightInTableRows>\n'
        s += f'{t}\t<AutoInsertNewRow>true</AutoInsertNewRow>\n'
        s += (f'{t}\t<DataPath>{path}</DataPath>\n{t}\t<RowFilter xsi:nil="true"/>\n'
              f'{t}\t<ContextMenu name="{name}КонтекстноеМеню" id="{self.nid()}"/>\n'
              f'{t}\t<AutoCommandBar name="{name}КоманднаяПанель" id="{self.nid()}">\n')
        if not std_buttons:
            s += f'{t}\t\t<Autofill>false</Autofill>\n'
        if buttons:
            s += f'{t}\t\t<ChildItems>\n'
            for bname, cmd in buttons:
                s += (f'{t}\t\t\t<Button name="{name}{bname}" id="{self.nid()}">\n{t}\t\t\t\t<Type>CommandBarButton</Type>\n'
                      f'{t}\t\t\t\t<CommandName>Form.Command.{cmd}</CommandName>\n'
                      f'{t}\t\t\t\t<ExtendedTooltip name="{name}{bname}РасширеннаяПодсказка" id="{self.nid()}"/>\n{t}\t\t\t</Button>\n')
            s += f'{t}\t\t</ChildItems>\n'
        s += f'{t}\t</AutoCommandBar>\n{t}\t<ExtendedTooltip name="{name}РасширеннаяПодсказка" id="{self.nid()}"/>\n'
        for add, typ in [('СтрокаПоиска', 'SearchStringRepresentation'), ('СостояниеПросмотра', 'ViewStatusRepresentation'),
                         ('УправлениеПоиском', 'SearchControl')]:
            tag = {'СтрокаПоиска': 'SearchStringAddition', 'СостояниеПросмотра': 'ViewStatusAddition',
                   'УправлениеПоиском': 'SearchControlAddition'}[add]
            s += (f'{t}\t<{tag} name="{name}{add}" id="{self.nid()}">\n{t}\t\t<AdditionSource>\n'
                  f'{t}\t\t\t<Item>{name}</Item>\n{t}\t\t\t<Type>{typ}</Type>\n{t}\t\t</AdditionSource>\n'
                  f'{t}\t\t<ContextMenu name="{name}{add}КонтекстноеМеню" id="{self.nid()}"/>\n'
                  f'{t}\t\t<ExtendedTooltip name="{name}{add}РасширеннаяПодсказка" id="{self.nid()}"/>\n{t}\t</{tag}>\n')
        s += self._events(events, ind + 1).lstrip('\n')
        if events:
            s += '\n'
        s += f'{t}\t<ChildItems>\n'
        s += '\n'.join(self.input(c[0], c[1], ro=c[2], ind=ind + 2, width=(c[3] if len(c) > 3 else None)) for c in columns)
        s += f'\n{t}\t</ChildItems>\n{t}</Table>'
        return s

    def spreadsheet(self, name, path, ind=2, events=None):
        t = '\t' * ind
        s = (f'{t}<SpreadSheetDocumentField name="{name}" id="{self.nid()}">\n{t}\t<DataPath>{path}</DataPath>\n'
             f'{t}\t<TitleLocation>None</TitleLocation>\n'
             f'{t}\t<ShowGrid>false</ShowGrid>\n{t}\t<ShowHeaders>false</ShowHeaders>\n'
             f'{t}\t<VerticalScrollBar>true</VerticalScrollBar>\n{t}\t<HorizontalScrollBar>true</HorizontalScrollBar>\n'
             )
        s += self._tail(name, t) + self._events(events, ind + 1)
        return s + f'\n{t}</SpreadSheetDocumentField>'

    def _events(self, events, ind):
        if not events:
            return ''
        t = '\t' * ind
        return (f'\n{t}<Events>\n' + '\n'.join(f'{t}\t<Event name="{e}">{h}</Event>' for e, h in events)
                + f'\n{t}</Events>')

    def attr(self, name, title, tp=None, columns=None, raw_type=None):
        t = '\t\t'
        s = f'{t}<Attribute name="{name}" id="{self.attr_id}">\n' + loc('Title', title, 3) + '\n'
        self.attr_id += 1
        if raw_type:
            s += f'{t}\t<Type>\n{t}\t\t<v8:Type{raw_type}</v8:Type>\n{t}\t</Type>\n'
        elif columns is not None:
            s += f'{t}\t<Type>\n{t}\t\t<v8:Type>v8:ValueTable</v8:Type>\n{t}\t</Type>\n{t}\t<Columns>\n'
            for i, (cn, ct, ctp) in enumerate(columns, 1):
                s += f'{t}\t\t<Column name="{cn}" id="{i}">\n' + loc('Title', ct, 5) + '\n' + type_xml(ctp, 5) + f'\n{t}\t\t</Column>\n'
            s += f'{t}\t</Columns>\n'
        else:
            s += type_xml(tp, 3) + '\n'
        self.attrs.append(s + f'{t}</Attribute>')

    def command(self, name, title, tooltip=None):
        t = '\t\t'
        self.cmds.append(f'{t}<Command name="{name}" id="{len(self.cmds) + 1}">\n' + loc('Title', title, 3) + '\n'
                         + loc('ToolTip', tooltip or title, 3) + f'\n{t}\t<Action>{name}</Action>\n{t}</Command>')

    def render(self, items):
        ev = ''
        if self.events:
            ev = '\t<Events>\n' + '\n'.join(f'\t\t<Event name="{e}">{h}</Event>' for e, h in self.events) + '\n\t</Events>\n'
        return (f'﻿<?xml version="1.0" encoding="UTF-8"?>\n<Form {NS_FORM}>\n'
                + loc('Title', self.title, 1) + '\n'
                + '\t<WindowOpeningMode>DontBlock</WindowOpeningMode>\n\t<AutoTitle>false</AutoTitle>\n'
                '\t<Group>Vertical</Group>\n\t<VerticalScroll>useIfNecessary</VerticalScroll>\n'
                '\t<AutoCommandBar name="ФормаКоманднаяПанель" id="-1">\n\t\t<Autofill>false</Autofill>\n\t</AutoCommandBar>\n'
                + ev + '\t<ChildItems>\n' + '\n'.join(items) + '\n\t</ChildItems>\n'
                + '\t<Attributes>\n' + '\n'.join(self.attrs) + '\n\t</Attributes>\n'
                + ('\t<Commands>\n' + '\n'.join(self.cmds) + '\n\t</Commands>\n' if self.cmds else '')
                + '</Form>')


def data_processor(name, title, form_xml, explanation=''):
    path = f'DataProcessor/{name}'
    gt = generated_types(path, name, [('DataProcessorObject', 'Object'), ('DataProcessorManager', 'Manager')])
    write(ROOT, f'DataProcessors/{name}.xml', md_file(f'''\t<DataProcessor uuid="{uid(path)}">
{gt}
\t\t<Properties>
\t\t\t<Name>{name}</Name>
{syn(title, 3)}
\t\t\t<Comment/>
\t\t\t<UseStandardCommands>true</UseStandardCommands>
\t\t\t<DefaultForm>DataProcessor.{name}.Form.Форма</DefaultForm>
\t\t\t<AuxiliaryForm/>
\t\t\t<IncludeHelpInContents>false</IncludeHelpInContents>
\t\t\t<ExtendedPresentation/>
{loc('Explanation', explanation, 3)}
\t\t</Properties>
\t\t<ChildObjects>
\t\t\t<Form>Форма</Form>
\t\t</ChildObjects>
\t</DataProcessor>'''))
    write(ROOT, f'DataProcessors/{name}/Forms/Форма.xml', md_file(f'''\t<Form uuid="{uid(path, 'form')}">
\t\t<Properties>
\t\t\t<Name>Форма</Name>
{syn('Форма', 3)}
\t\t\t<Comment/>
\t\t\t<FormType>Managed</FormType>
\t\t\t<IncludeHelpInContents>false</IncludeHelpInContents>
\t\t\t<UsePurposes>
\t\t\t\t<v8:Value xsi:type="app:ApplicationUsePurpose">PlatformApplication</v8:Value>
\t\t\t</UsePurposes>
\t\t\t<UseInInterfaceCompatibilityMode>Any</UseInInterfaceCompatibilityMode>
\t\t\t<ExtendedPresentation/>
\t\t</Properties>
\t</Form>'''))
    write(ROOT, f'DataProcessors/{name}/Forms/Форма/Ext/Form.xml', form_xml)
    children['DataProcessor'].append(name)


def form_invitations():
    f = Form('Мои приглашения на совещания')
    f.events = [('OnCreateAtServer', 'ПриСозданииНаСервере')]
    f.attr('Приглашения', 'Приглашения', columns=[
        ('Совещание', 'Совещание', MEETING), ('Когда', 'Когда', 'string:40'), ('Тема', 'Тема', 'string:150'),
        ('Начало', 'Начало', 'datetime'),
        ('Окончание', 'Окончание', 'datetime'), ('Организатор', 'Организатор', USERS),
        ('СтатусОтвета', 'Мой ответ', E_ANSWER), ('ПричинаОтказа', 'Причина отказа', 'string:0'),
        ('СтатусСовещания', 'Статус совещания', E_STATUS), ('Комментарий', 'Комментарий организатора', 'string:0')])
    f.attr('ТолькоБудущие', 'Только будущие', 'boolean')
    f.command('Участвую', 'Участвую', 'Подтвердить участие в выбранном совещании')
    f.command('НеМогу', 'Не могу', 'Отказаться от участия с указанием причины')
    f.command('Обновить', 'Обновить')
    items = [
        f.group('Шапка', lambda i: [f.checkbox('ТолькоБудущие', 'ТолькоБудущие', ind=i)]),
        f.table('Приглашения', 'Приглашения', [
            ('ПриглашенияКогда', 'Приглашения.Когда', True, 14), ('ПриглашенияТема', 'Приглашения.Тема', True, 28),
            ('ПриглашенияСтатусСовещания', 'Приглашения.СтатусСовещания', True, 12),
            ('ПриглашенияСтатусОтвета', 'Приглашения.СтатусОтвета', True, 10),
            ('ПриглашенияПричинаОтказа', 'Приглашения.ПричинаОтказа', True),
            ('ПриглашенияОрганизатор', 'Приглашения.Организатор', True),
            ('ПриглашенияКомментарий', 'Приглашения.Комментарий', True)],
            buttons=[('Участвую', 'Участвую'), ('НеМогу', 'НеМогу'), ('Обновить', 'Обновить')], ro=True,
            events=[('Selection', 'ПриглашенияВыбор')]),
    ]
    # чекбокс «Только будущие» перечитывает список
    items[0] = items[0].replace('<CheckBoxType>Auto</CheckBoxType>',
                                '<CheckBoxType>Auto</CheckBoxType>\n\t\t\t\t\t<Events>\n\t\t\t\t\t\t<Event name="OnChange">ТолькоБудущиеПриИзменении</Event>\n\t\t\t\t\t</Events>')
    return f.render(items)


def form_grid():
    f = Form('Занятость на день')
    f.events = [('OnCreateAtServer', 'ПриСозданииНаСервере')]
    f.attr('День', 'День', 'date')
    f.attr('Участники', 'Сотрудники', columns=[('Пользователь', 'Сотрудник', USERS)])
    f.attr('Ресурсы', 'Ресурсы', columns=[('Ресурс', 'Ресурс', RES)])
    f.attr('Сетка', 'Сетка', raw_type=' xmlns:mxl="http://v8.1c.ru/8.2/data/spreadsheet">mxl:SpreadsheetDocument')
    f.command('Обновить', 'Обновить', 'Построить сетку занятости')
    f.command('ПредыдущийДень', '< День')
    f.command('СледующийДень', 'День >')
    items = [
        f.group('Шапка', lambda i: [f.button('ПредыдущийДень', 'ПредыдущийДень', ind=i),
                                    f.input('День', 'День', ind=i, events=[('OnChange', 'ДеньПриИзменении')]),
                                    f.button('СледующийДень', 'СледующийДень', ind=i),
                                    f.button('Обновить', 'Обновить', ind=i, default=True)]),
        f.group('Основная', lambda i: [
            f.group('Отбор', lambda j: [
                f.table('Участники', 'Участники', [('УчастникиПользователь', 'Участники.Пользователь', False)],
                        ind=j, std_buttons=True, height=8, width=26),
                f.table('Ресурсы', 'Ресурсы', [('РесурсыРесурс', 'Ресурсы.Ресурс', False)],
                        ind=j, std_buttons=True, height=5, width=26)], ind=i, horizontal=False),
            f.spreadsheet('Сетка', 'Сетка', ind=i, events=[('DetailProcessing', 'СеткаОбработкаРасшифровки')])]),
    ]
    return f.render(items)


def form_metric():
    f = Form('Доля состоявшихся совещаний')
    f.events = [('OnCreateAtServer', 'ПриСозданииНаСервере')]
    f.attr('НачалоПериода', 'С', 'date')
    f.attr('КонецПериода', 'По', 'date')
    f.attr('Подтверждённых', 'Подтверждённых совещаний', 'number:10,0')
    f.attr('Состоялось', 'Из них состоялось', 'number:10,0')
    f.attr('Процент', 'Доля, %', 'number:5,1')
    f.attr('ТекстЦели', 'Цель', 'string:200')
    f.attr('БезИтога', 'Прошедшие подтверждённые без отметки итога', columns=[
        ('Совещание', 'Совещание', MEETING), ('Тема', 'Тема', 'string:150'), ('Окончание', 'Окончание', 'datetime')])
    f.command('Рассчитать', 'Рассчитать')
    items = [
        f.group('Период', lambda i: [f.input('НачалоПериода', 'НачалоПериода', ind=i),
                                     f.input('КонецПериода', 'КонецПериода', ind=i),
                                     f.button('Рассчитать', 'Рассчитать', ind=i, default=True)]),
        f.group('Цифры', lambda i: [f.input('Подтверждённых', 'Подтверждённых', ro=True, ind=i),
                                    f.input('Состоялось', 'Состоялось', ro=True, ind=i),
                                    f.input('Процент', 'Процент', ro=True, ind=i)]),
        f.label('ТекстЦели', 'ТекстЦели', bold=True),
        f.table('БезИтога', 'БезИтога', [('БезИтогаОкончание', 'БезИтога.Окончание', True),
                                         ('БезИтогаТема', 'БезИтога.Тема', True)], ro=True,
                events=[('Selection', 'БезИтогаВыбор')]),
    ]
    return f.render(items)


def form_fill():
    f = Form('Заполнение тестовыми данными')
    f.events = [('OnCreateAtServer', 'ПриСозданииНаСервере')]
    f.attr('СоздаватьПользователейИБ', 'Создать пользователей для входа (пароль 123)', 'boolean')
    f.attr('Отчёт', 'Результат', 'string:0')
    f.command('Заполнить', 'Заполнить', 'Создать переговорные, Zoom-аккаунты, пользователей и примеры совещаний')
    items = [
        f.checkbox('СоздаватьПользователейИБ', 'СоздаватьПользователейИБ'),
        f.button('Заполнить', 'Заполнить', default=True),
        f.input('Отчёт', 'Отчёт', ro=True, extra='\t\t\t<VerticalStretch>true</VerticalStretch>\n\t\t\t<MultiLine>true</MultiLine>'),
    ]
    return f.render(items)


# ---------------------------------------------------------------- роль и подсистема
def role():
    name = f'{P}ИспользованиеСовещаний'
    write(ROOT, f'Roles/{name}.xml', md_file(f'''\t<Role uuid="{uid('Role', name)}">
\t\t<Properties>
\t\t\t<Name>{name}</Name>
{syn('Использование совещаний', 3)}
\t\t\t<Comment/>
\t\t</Properties>
\t</Role>'''))
    rights = {
        'Catalog': ['Read', 'Insert', 'Update', 'Delete', 'View', 'InteractiveInsert', 'Edit',
                    'InteractiveSetDeletionMark', 'InteractiveClearDeletionMark', 'InputByString'],
        'Document': ['Read', 'Insert', 'Update', 'Delete', 'Posting', 'UndoPosting', 'View', 'InteractiveInsert', 'Edit',
                     'InteractiveSetDeletionMark', 'InteractiveClearDeletionMark', 'InteractivePosting',
                     'InteractivePostingRegular', 'InteractiveUndoPosting', 'InteractiveChangeOfPosted', 'InputByString'],
        'InformationRegister': ['Read', 'Update', 'View'],
        'DataProcessor': ['Use', 'View'],
        'Subsystem': ['View'],
    }
    objs = [('Catalog', f'{P}РесурсыВстреч'), ('Document', f'{P}Совещание'),
            ('InformationRegister', f'{P}БроньРесурсов'), ('InformationRegister', f'{P}ЗанятостьУчастников'),
            ('Subsystem', f'{P}Совещания')]
    # «Заполнение тестовыми данными» — только для администратора (у него «Полные права»)
    objs += [('DataProcessor', n) for n in children['DataProcessor'] if n != f'{P}ЗаполнениеТестовымиДанными']
    body = ''
    for kind, n in objs:
        body += f'\t<object>\n\t\t<name>{kind}.{n}</name>\n'
        for r in rights[kind]:
            body += f'\t\t<right>\n\t\t\t<name>{r}</name>\n\t\t\t<value>true</value>\n\t\t</right>\n'
        body += '\t</object>\n'
    for c in ['ПроверитьЗанятость', 'Отменить', 'Состоялось', 'НеСостоялось']:
        body += (f'\t<object>\n\t\t<name>Document.{P}Совещание.Command.{c}</name>\n\t\t<right>\n\t\t\t<name>View</name>\n'
                 '\t\t\t<value>true</value>\n\t\t</right>\n\t</object>\n')
    write(ROOT, f'Roles/{name}/Ext/Rights.xml',
          '﻿<?xml version="1.0" encoding="UTF-8"?>\n<Rights xmlns="http://v8.1c.ru/8.2/roles" '
          'xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:type="Rights" version="2.21">\n\t<setForNewObjects>false</setForNewObjects>\n'
          '\t<setForAttributesByDefault>true</setForAttributesByDefault>\n'
          '\t<independentRightsOfChildObjects>false</independentRightsOfChildObjects>\n' + body + '</Rights>')
    children['Role'].append(name)


def subsystem():
    name = f'{P}Совещания'
    content = [f'Document.{P}Совещание', f'Catalog.{P}РесурсыВстреч'] + [f'DataProcessor.{n}' for n in children['DataProcessor']]
    items = '\n'.join(f'\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">{c}</xr:Item>' for c in content)
    write(ROOT, f'Subsystems/{name}.xml', md_file(f'''\t<Subsystem uuid="{uid('Subsystem', name)}">
\t\t<Properties>
\t\t\t<Name>{name}</Name>
{syn('Совещания', 3)}
\t\t\t<Comment/>
\t\t\t<IncludeHelpInContents>true</IncludeHelpInContents>
\t\t\t<IncludeInCommandInterface>true</IncludeInCommandInterface>
\t\t\t<UseOneCommand>false</UseOneCommand>
{loc('Explanation', 'Планирование внутренних совещаний: приглашения, бронь переговорных и Zoom, занятость, метрика', 3)}
\t\t\t<Picture/>
\t\t\t<Content>
{items}
\t\t\t</Content>
\t\t</Properties>
\t\t<ChildObjects/>
\t</Subsystem>'''))
    children['Subsystem'].append(name)


# ---------------------------------------------------------------- конфигурация расширения
def configuration():
    class_ids = ['9cd510cd-abfc-11d4-9434-004095e12fc7', '9fcd25a0-4822-11d4-9414-008048da11f9',
                 'e3687481-0a87-462c-a166-9f34594f9bba', '9de14907-ec23-4a07-96f0-85521cb6b53b',
                 '51f2d5d8-ea4d-4064-8892-82951750031e', 'e68182ea-4237-4383-967f-90c1e3370bc7',
                 'fb282519-d103-4dd3-bc12-cb271d631dfc']
    contained = '\n'.join(f'\t\t\t<xr:ContainedObject>\n\t\t\t\t<xr:ClassId>{c}</xr:ClassId>\n'
                          f'\t\t\t\t<xr:ObjectId>{uid("extcfg", c)}</xr:ObjectId>\n\t\t\t</xr:ContainedObject>'
                          for c in class_ids)
    order = ['Language', 'Subsystem', 'Role', 'CommonModule', 'Catalog', 'Document', 'Enum',
             'InformationRegister', 'DataProcessor']
    ch = '\n'.join(f'\t\t\t<{k}>{n}</{k}>' for k in order for n in children[k])
    write(ROOT, 'Configuration.xml', md_file(f'''\t<Configuration uuid="{uid('extcfg')}">
\t\t<InternalInfo>
{contained}
\t\t</InternalInfo>
\t\t<Properties>
\t\t\t<ObjectBelonging>Adopted</ObjectBelonging>
\t\t\t<Name>{EXT}</Name>
{syn('Внутренние совещания', 3)}
\t\t\t<Comment/>
\t\t\t<ConfigurationExtensionPurpose>AddOn</ConfigurationExtensionPurpose>
\t\t\t<KeepMappingToExtendedConfigurationObjectsByIDs>false</KeepMappingToExtendedConfigurationObjectsByIDs>
\t\t\t<NamePrefix>{P}</NamePrefix>
\t\t\t<ConfigurationExtensionCompatibilityMode>Version8_5_1</ConfigurationExtensionCompatibilityMode>
\t\t\t<DefaultRunMode>ManagedApplication</DefaultRunMode>
\t\t\t<UsePurposes>
\t\t\t\t<v8:Value xsi:type="app:ApplicationUsePurpose">PlatformApplication</v8:Value>
\t\t\t</UsePurposes>
\t\t\t<ScriptVariant>Russian</ScriptVariant>
\t\t\t<DefaultRoles>
\t\t\t\t<xr:Item xsi:type="xr:MDObjectRef">Role.{P}ИспользованиеСовещаний</xr:Item>
\t\t\t</DefaultRoles>
\t\t\t<Vendor>Команда ПП УрФУ</Vendor>
\t\t\t<Version>1.0.0</Version>
\t\t\t<DefaultLanguage>Language.Русский</DefaultLanguage>
{loc('BriefInformation', 'Планирование внутренних совещаний для 1С:УНФ', 3)}
\t\t\t<DetailedInformation/>
\t\t\t<Copyright/>
\t\t\t<VendorInformationAddress/>
\t\t\t<ConfigurationInformationAddress/>
\t\t\t<InterfaceCompatibilityMode>TaxiEnableVersion8_5</InterfaceCompatibilityMode>
\t\t</Properties>
\t\t<ChildObjects>
{ch}
\t\t</ChildObjects>
\t</Configuration>'''))


def main():
    adopted()
    enum(f'{P}ВидыРесурсов', 'Виды ресурсов встреч', [('Переговорная', 'Переговорная'), ('Zoom', 'Zoom-аккаунт')])
    enum(f'{P}СтатусыОтвета', 'Статусы ответа на приглашение',
         [('НеОтветил', 'Не ответил'), ('Участвую', 'Участвую'), ('НеМогу', 'Не могу')])
    enum(f'{P}СтатусыСовещания', 'Статусы совещания',
         [('Запланировано', 'Запланировано'), ('Перенесено', 'Перенесено'), ('Отменено', 'Отменено'),
          ('Состоялось', 'Состоялось'), ('НеСостоялось', 'Не состоялось')])
    catalog(f'{P}РесурсыВстреч', 'Переговорные и Zoom-аккаунты', [
        ('ВидРесурса', 'Вид', E_KIND), ('Вместимость', 'Вместимость, человек', 'number:4,0'),
        ('СсылкаПодключения', 'Ссылка подключения', 'string:500'), ('Комментарий', 'Комментарий', 'string:0')],
        'Переговорные и Zoom-аккаунты')
    inforeg(f'{P}БроньРесурсов', 'Бронь ресурсов встреч', [('Ресурс', 'Ресурс', RES), ('Совещание', 'Совещание', MEETING)],
            [('Начало', 'Начало', 'datetime'), ('Окончание', 'Окончание', 'datetime')])
    inforeg(f'{P}ЗанятостьУчастников', 'Занятость участников совещаний', [('Пользователь', 'Пользователь', USERS), ('Совещание', 'Совещание', MEETING)],
            [('Начало', 'Начало', 'datetime'), ('Окончание', 'Окончание', 'datetime')])
    document()
    common_module(f'{P}Тесты', server=True)
    common_module(f'{P}СлужебныйВызовСервера', server=True, server_call=True)
    common_module(f'{P}ТестыКлиент', server=False, client=True)
    common_module(f'{P}КомандыКлиент', server=False, client=True)
    common_module(f'{P}Совещания', server=True)
    common_module(f'{P}СовещанияВызовСервера', server=True, server_call=True)
    common_module(f'{P}Занятость', server=True, server_call=True)
    common_module(f'{P}Метрики', server=True, server_call=True)
    common_module(f'{P}ТестовыеДанные', server=True)
    data_processor(f'{P}МоиПриглашения', 'Мои приглашения', form_invitations(),
                   'Совещания, куда вас пригласили: ответить «Участвую» или «Не могу»')
    data_processor(f'{P}ЗанятостьНаДень', 'Занятость на день', form_grid(),
                   'Сетка занятости сотрудников и переговорных по получасам')
    data_processor(f'{P}ДоляСостоявшихся', 'Доля состоявшихся совещаний', form_metric(),
                   'Метрика: сколько подтверждённых совещаний состоялось (цель 60%)')
    data_processor(f'{P}ЗаполнениеТестовымиДанными', 'Заполнение тестовыми данными', form_fill(),
                   'Создать демо-данные для показа модуля')
    role()
    subsystem()
    configuration()
    print('generated:', {k: len(v) for k, v in children.items()})


if __name__ == '__main__':
    main()
