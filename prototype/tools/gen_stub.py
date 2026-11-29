"""Крошечная конфигурация-заглушка для быстрых прогонов тестов расширения.

Содержит только то, что расширение берёт из УНФ: язык «Русский»,
справочник «Пользователи» (Наименование + ИдентификаторПользователяИБ)
и модуль управляемого приложения с ПриНачалеРаботыСистемы.
Реальная проверка — всё равно в базе УНФ (scripts/load.sh без STUB=1).

Запуск: python3 tools/gen_stub.py <каталог>
"""
import sys
from md import md_file, write, uid, syn, attribute, fixed_types, UNF_USERS_UUID, UNF_USERS_TYPES, UNF_LANG_UUID

root = sys.argv[1]
CFG = 'Заглушка'

CLASS_IDS = ['9cd510cd-abfc-11d4-9434-004095e12fc7', '9fcd25a0-4822-11d4-9414-008048da11f9',
             'e3687481-0a87-462c-a166-9f34594f9bba', '9de14907-ec23-4a07-96f0-85521cb6b53b',
             '51f2d5d8-ea4d-4064-8892-82951750031e', 'e68182ea-4237-4383-967f-90c1e3370bc7',
             'fb282519-d103-4dd3-bc12-cb271d631dfc']
contained = '\n'.join(
    f'\t\t\t<xr:ContainedObject>\n\t\t\t\t<xr:ClassId>{c}</xr:ClassId>\n'
    f'\t\t\t\t<xr:ObjectId>{uid("stubcfg", c)}</xr:ObjectId>\n\t\t\t</xr:ContainedObject>' for c in CLASS_IDS)

write(root, 'Configuration.xml', md_file(f'''\t<Configuration uuid="{uid('stubcfg')}">
\t\t<InternalInfo>
{contained}
\t\t</InternalInfo>
\t\t<Properties>
\t\t\t<Name>{CFG}</Name>
{syn('Заглушка УНФ для тестов', 3)}
\t\t\t<Comment/>
\t\t\t<NamePrefix/>
\t\t\t<ConfigurationExtensionCompatibilityMode>Version8_5_1</ConfigurationExtensionCompatibilityMode>
\t\t\t<DefaultRunMode>ManagedApplication</DefaultRunMode>
\t\t\t<UsePurposes>
\t\t\t\t<v8:Value xsi:type="app:ApplicationUsePurpose">PlatformApplication</v8:Value>
\t\t\t</UsePurposes>
\t\t\t<ScriptVariant>Russian</ScriptVariant>
\t\t\t<DefaultRoles/>
\t\t\t<Vendor/>
\t\t\t<Version>1.0</Version>
\t\t\t<DefaultLanguage>Language.Русский</DefaultLanguage>
\t\t\t<DataLockControlMode>Managed</DataLockControlMode>
\t\t\t<ObjectAutonumerationMode>NotAutoFree</ObjectAutonumerationMode>
\t\t\t<ModalityUseMode>DontUse</ModalityUseMode>
\t\t\t<SynchronousPlatformExtensionAndAddInCallUseMode>DontUse</SynchronousPlatformExtensionAndAddInCallUseMode>
\t\t\t<InterfaceCompatibilityMode>TaxiEnableVersion8_5</InterfaceCompatibilityMode>
\t\t\t<CompatibilityMode>Version8_5_1</CompatibilityMode>
\t\t</Properties>
\t\t<ChildObjects>
\t\t\t<Language>Русский</Language>
\t\t\t<Catalog>Пользователи</Catalog>
\t\t</ChildObjects>
\t</Configuration>'''))

write(root, 'Languages/Русский.xml', md_file(f'''\t<Language uuid="{UNF_LANG_UUID}">
\t\t<Properties>
\t\t\t<Name>Русский</Name>
{syn('Русский', 3)}
\t\t\t<Comment/>
\t\t\t<LanguageCode>ru</LanguageCode>
\t\t</Properties>
\t</Language>'''))

cat = 'Пользователи'
# UUID и типы те же, что у Справочник.Пользователи в УНФ — расширение подходит к обеим базам
gt = fixed_types(cat, UNF_USERS_TYPES)
write(root, f'Catalogs/{cat}.xml', md_file(f'''\t<Catalog uuid="{UNF_USERS_UUID}">
{gt}
\t\t<Properties>
\t\t\t<Name>{cat}</Name>
{syn('Пользователи', 3)}
\t\t\t<Comment/>
\t\t\t<Hierarchical>false</Hierarchical>
\t\t\t<UseStandardCommands>true</UseStandardCommands>
\t\t\t<Owners/>
\t\t\t<CodeLength>0</CodeLength>
\t\t\t<DescriptionLength>100</DescriptionLength>
\t\t\t<CodeType>String</CodeType>
\t\t\t<CodeAllowedLength>Variable</CodeAllowedLength>
\t\t\t<CheckUnique>false</CheckUnique>
\t\t\t<Autonumbering>false</Autonumbering>
\t\t\t<DefaultPresentation>AsDescription</DefaultPresentation>
\t\t\t<InputByString>
\t\t\t\t<xr:Field>Catalog.Пользователи.StandardAttribute.Description</xr:Field>
\t\t\t</InputByString>
\t\t\t<DataLockControlMode>Managed</DataLockControlMode>
\t\t</Properties>
\t\t<ChildObjects>
{attribute('stub/' + cat, 'Attribute', 'ИдентификаторПользователяИБ', 'Идентификатор пользователя ИБ', 'uuid', use_for_item=True)}
\t\t</ChildObjects>
\t</Catalog>'''))

write(root, 'Ext/ManagedApplicationModule.bsl',
      '// Заглушка: в УНФ здесь большой модуль БСП.\nПроцедура ПриНачалеРаботыСистемы()\nКонецПроцедуры\n')
print('stub generated in', root)
