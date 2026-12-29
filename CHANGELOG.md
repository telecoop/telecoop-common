# Changelog

## 1.48.0 (2026-12-29)

### Features

- **nats:** added preprocess method and a signal to reload conf (0554601)

## 1.47.0 (2026-12-24)

### Features

- **sellsy:** add abstract methods to base connector (f0de438)
- **models:** merge CRM client model from facturation (499e052)
- **sellsy:** add new bool field generateInvoices (2c2545e)

## 1.46.0 (2026-12-24)

### Features

- **nats:** add drain method (bf9263a)

### Bug Fixes

- do not check isLastInvoice to determine invoice document type (41ba02c)
- **telecommown:** wrong args length check (ccaf1ee)

## 1.45.0 (2026-12-21)

### Features

- **model:** allow to add meta fields starting with underscore (2c7dadc)

## 1.44.0 (2026-12-14)

### Bug Fixes

- **sellsy:** make sure we send timestamp as int when creating payments in
  Sellsy (bbf35e7)

### Features

- **telecommown:** add tool to get events from telecommown API (d46f3af)
- **models:** allow to pass pseudo fields (4361ed7)
- **sellsy:** added fields for opportunities (e42eab2)

## 1.43.2 (2026-12-07)

### Bug Fixes

- **sellsyOpportunity:** set default value so that attribute is available
  (3808e53)

## 1.43.1 (2026-12-04)

### Bug Fixes

- **utils:** fixed some steps ids (64b16a5)

## 1.43.0 (2026-12-03)

### Features

- **sellsy:** added fields for opportunities (e42eab2)

## 1.42.0 (2026-12-02)

### Features

- **sellsy:** allow sending emails to creditnotes (ad42bda)

## 1.41.0 (2026-12-01)

### Bug Fixes

- **sellsy:** add missing eventType 'client' (d0c48c5)

### Features

- **operator:** add base operator class, and add tests (8ac2d02)

## 1.40.1 (2026-11-20)

### Bug Fixes

- **prospect:** somehow forgot a git add, oupsie (e068c33)

## 1.40.0 (2026-11-20)

### Features

- **sellsy:** don't retry on E_PARAM_INVALID (7c79600)

### Bug Fixes

- **sellsy:** fix plan references in sellsyValues (cdc4069)
- **sellsy:** rename id to clientId in getClient function (b0c9cbd)
- **model:** set default client discounts to 0 (ced8552)

## 1.39.0 (2026-11-19)

### Features

- **sellsy:** added prospects (0cf7873)

## 1.38.1 (2026-11-10)

### Bug Fixes

- **nats:** also change log level of handlers (7a02e75)

## 1.38.0 (2026-11-10)

### Bug Fixes

- **sellsy:** add E_OBJ_NOT_EDITABLE to known sellsy errors (5851a93)

### Features

- **nats:** added logLevelUp and logLevelDown on worker (686c59b)

## 1.37.3 (2026-11-03)

### Bug Fixes

- **sellsy:** use right field to get service amountTaxFree (4422c6f)

## 1.37.2 (2026-11-03)

### Bug Fixes

- **sellsy:** better error handling in getTaxes (cfae9ea)

## 1.37.1 (2026-11-02)

### Bug Fixes

- **sellsy:** Catalog, return amount in taxfree value (ceb8656)

## 1.37.0 (2026-10-28)

### Features

- **sellsy:** add cancel function (b4ffe12)

## 1.36.2 (2026-10-28)

### Bug Fixes

- **sellsy:** add tests on getTaxId (14a99d8)
- **sellsy:** add E_PARAM_MISSING to retry exclude list (c6401a5)
- **sellsy:** don't retry on E_OBJ_NOT_LOADABLE (1d00294)

## 1.36.1 (2026-10-21)

### Bug Fixes

- **sellsy:** missing 'data' in getClientProFiles result parsing (4dbc620)

## 1.36.0 (2026-10-20)

### Bug Fixes

- **sellsy:** fixed file upload -> two parameters were swapped (23ed2d1)
- **runner:** set email templates only if config exists (cf3b7ff)

### Features

- **models:** add fields to CRM model (d05a7bd)

## 1.35.3 (2026-10-20)

### Bug Fixes

- **sellsy:** fixed file upload -> two parameters were swapped (23ed2d1)

## 1.35.2 (2026-10-16)

### Bug Fixes

- **runner:** set email templates only if config exists (cf3b7ff)

## 1.35.1 (2026-10-15)

### Bug Fixes

- **models:** rename args and fixed reference typo (a449bcd)

## 1.35.0 (2026-10-15)

### Features

- **models:** update TcDataClassBase and add Crm_Client (a794e3c)
- **sellsyConnector:** raise error on empty getClientFromRef result (5b6f360)

### Bug Fixes

- **sellsy:** set default values to refereeCode and promoCode (c94fab6)
- **sellsyClient:** add isPro argument (8a39b90)
- Added missing staff in dev (9ca2312)
- **nats:** fixed python 3.14 error on asyncio.get_event_loop (e0d3430)

## 1.34.2 (2026-10-15)

### Bug Fixes

- Added missing staff in dev (9ca2312)

## 1.34.1 (2026-10-13)

### Bug Fixes

- **nats:** fixed python 3.14 error on asyncio.get_event_loop (e0d3430)

## 1.34.0 (2026-10-12)

### Documentation

- realign CHANGELOG with new format (e9d3bc3)

### Features

- **sellsy:** add readline package to allow interactive shell history navigation
  (2cec7ff)
- **runner:** adding interactive shell (a9d4359)

### Bug Fixes

- **api:** typo in promo-code 'scope' (58603e8)
- **sellsy:** incorrect result parsing getClientRef of v1 client (d1f5825)

## 1.33.2 (2026-10-07)

### Bug Fixes

- **sellsy:** wrong call to Individual on deleteFiles (31447f2)

## 1.33.1

Fix:

- sellsy: catch sellsy api error

## 1.33.0

Features:

- sellsy:
  - V2 connector is now operational
  - adding entrypoint to get service categories
  - adding support for File operations
  - task: affect task to common support staff by default

Quality:

- sellsy: add paymentId on stripe failure

## 1.32.1

Quality:

- operators: move bazile and phenix to opertos subfolder, and add typings

## 1.32.0

Features:

- upgrading dependencies
- nats: increase nats verbosity for received message
- bazile: improve Bazile API auth error
- runner: remove password from db connect string log
- toolbox: bazile add get-token command

Quality:

- sellsy: reorganize class field order
- sellsy: adding typing and logs

## 1.31.1

Featuresgg:

- sellsy: adding params in E_OBJ_NOT_LOADABLE logs
- sellsy: adding funnel New Line
- sellsy: raise error when cannot find opp status

Quality:

- operator: improve debug log

## 1.31.0

Feature:

- toolbox:selly: add tool to create opportunities

Quality:

- runner: move connectors from cli.py to common Runner
- sellsy: use common base class for v1 and v2 connectors

## 1.30.1

Fix:

- sellsy: add missing plan SerenPro

## 1.30.0

Feature:

- telecommown: adding new telecommown module

## 1.29.1

Feature

- runner: can now handle 'list' type in getArg

## 1.29.0

Feature

- sellsyV2: add function to link smartTags to objects in Sellsy

Quality

- sellsy: integrate unmaintained sellsyapi
- sellsy: split Sellsy v1 and v2
