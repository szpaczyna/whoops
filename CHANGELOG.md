# Changelog

## [1.5.3](https://github.com/szpaczyna/whoops/compare/v1.5.2...v1.5.3) (2026-12-27)


### Bug Fixes

* **deps:** update dependency apscheduler to v3.11.4 ([#83](https://github.com/szpaczyna/whoops/issues/83)) ([0c0ccc5](https://github.com/szpaczyna/whoops/commit/0c0ccc5269cd737e24851f561d54714466850f00))
* **deps:** update dependency twitter-bootstrap to v5 ([#79](https://github.com/szpaczyna/whoops/issues/79)) ([c0c346f](https://github.com/szpaczyna/whoops/commit/c0c346f914220a6ffdd1eb7752f83b9bc55a7322))

## [1.5.2](https://github.com/szpaczyna/whoops/compare/v1.5.1...v1.5.2) (2026-12-23)


### Bug Fixes

* address all ponytail-audit findings ([#85](https://github.com/szpaczyna/whoops/issues/85)) ([ae2b3f7](https://github.com/szpaczyna/whoops/commit/ae2b3f7eb02aca9519ba075c970ff0a37e872324))
* **deps:** update grafana/grafana docker tag to v13.4.1 ([#84](https://github.com/szpaczyna/whoops/issues/84)) ([55a684a](https://github.com/szpaczyna/whoops/commit/55a684abcc38264146a4cd121c8e33afcc6361e7))

## [1.5.1](https://github.com/szpaczyna/whoops/compare/v1.5.0...v1.5.1) (2026-12-20)


### Miscellaneous

* add Buy Me a Coffee funding link and badge ([#82](https://github.com/szpaczyna/whoops/issues/82)) ([1d459e1](https://github.com/szpaczyna/whoops/commit/1d459e1b21b361f5df058f2fceb5211b3803581f))


### CI/CD

* unify release-please, tests, and Renovate patch labels ([#77](https://github.com/szpaczyna/whoops/issues/77)) ([0a6704e](https://github.com/szpaczyna/whoops/commit/0a6704e52d65cdaecd6292944613911917669856))


### Documentation

* add AGENTS.md ([#81](https://github.com/szpaczyna/whoops/issues/81)) ([c8a8f64](https://github.com/szpaczyna/whoops/commit/c8a8f64c517069df4314c801a11ab1641752d83a))

## [1.5.0](https://github.com/szpaczyna/whoops/compare/v1.4.2...v1.5.0) (2026-12-11)


### Features

* explain authorization and import errors in logs and the UI ([#75](https://github.com/szpaczyna/whoops/issues/75)) ([db9e12c](https://github.com/szpaczyna/whoops/commit/db9e12c1a41cafb0d46c3099b9d6d9e8f92c7811))

## [1.4.2](https://github.com/szpaczyna/whoops/compare/v1.4.1...v1.4.2) (2026-12-11)


### Miscellaneous

* **deps:** update dependency twitter-bootstrap to v3.4.1 ([#67](https://github.com/szpaczyna/whoops/issues/67)) ([b942423](https://github.com/szpaczyna/whoops/commit/b94242314c5a354069bc967bd6f0ffa699ec4047))
* **deps:** update grafana/grafana docker tag to v13.4.0 ([#70](https://github.com/szpaczyna/whoops/issues/70)) ([eab511d](https://github.com/szpaczyna/whoops/commit/eab511dc9f37c6faa73e1f43081b7ab300a0f635))


### Documentation

* document configuration, upgrades and the REST API ([#73](https://github.com/szpaczyna/whoops/issues/73)) ([188b16d](https://github.com/szpaczyna/whoops/commit/188b16d107b03b3e4c0dcfe8e43a8ffb096b1556))

## [1.4.1](https://github.com/szpaczyna/whoops/compare/v1.4.0...v1.4.1) (2026-12-11)


### Bug Fixes

* **compose:** publish Whoops on port 5001 and mount dashboards as a directory ([#69](https://github.com/szpaczyna/whoops/issues/69)) ([81ef934](https://github.com/szpaczyna/whoops/commit/81ef93457f7c28386107e51f1191f9ad8d1abc93))
* **db:** reconnect after the database restarts ([#71](https://github.com/szpaczyna/whoops/issues/71)) ([069fee3](https://github.com/szpaczyna/whoops/commit/069fee33cac8b2d0c9a1b6a154d039c4f7230d59))

## [1.4.0](https://github.com/szpaczyna/whoops/compare/v1.3.8...v1.4.0) (2026-12-11)


### Features

* **compose:** add local stack with PostgreSQL and Grafana ([#65](https://github.com/szpaczyna/whoops/issues/65)) ([915256a](https://github.com/szpaczyna/whoops/commit/915256a84fa7003094267974e2861e00727786c3))


### Bug Fixes

* keep import tasks and tokens on network and bad-row errors ([#63](https://github.com/szpaczyna/whoops/issues/63)) ([dd4947d](https://github.com/szpaczyna/whoops/commit/dd4947db2bb554e9dbb8d8b40be4bfa8b61e22c4))


### Refactoring

* replace dynaconf, flask-restful and flask-bootstrap with Flask ([#64](https://github.com/szpaczyna/whoops/issues/64)) ([72dc2ae](https://github.com/szpaczyna/whoops/commit/72dc2aed8c0c24781b6a6c55213129150bd53a99))

## [1.3.8](https://github.com/szpaczyna/whoops/compare/v1.3.7...v1.3.8) (2026-12-10)


### Miscellaneous

* **deps:** update dependency sqlalchemy to v2.1.10 ([#60](https://github.com/szpaczyna/whoops/issues/60)) ([4f19d1c](https://github.com/szpaczyna/whoops/commit/4f19d1cf3bb1165db8caec0b1c55e85a48026b4e))
* **deps:** update python docker tag to v3.15.3 ([64c5e58](https://github.com/szpaczyna/whoops/commit/64c5e58c6cfeba00900f80bc11bb553966472871))

## [1.3.7](https://github.com/szpaczyna/whoops/compare/v1.3.6...v1.3.7) (2026-12-04)


### Miscellaneous

* **renovate:** add patch label for runtime dependency updates ([f96b4f8](https://github.com/szpaczyna/whoops/commit/f96b4f846cb75a0a348688246f7f1575d28697de))

## [1.3.6](https://github.com/szpaczyna/whoops/compare/v1.3.5...v1.3.6) (2026-12-04)


### Miscellaneous

* **ci:** list ghcr image in release notes ([#55](https://github.com/szpaczyna/whoops/issues/55)) ([4ecba70](https://github.com/szpaczyna/whoops/commit/4ecba702111dea183e0638f559af1f43a9abcfc8))
* **deps:** update dependency cryptography to v51 ([ac6f0fc](https://github.com/szpaczyna/whoops/commit/ac6f0fc87755af48caeefdb753ac41c79f78134e))

## [1.3.5](https://github.com/szpaczyna/whoops/compare/v1.3.4...v1.3.5) (2026-11-21)


### Bug Fixes

* **ci:** show only versioned image in release notes ([#52](https://github.com/szpaczyna/whoops/issues/52)) ([75cc5ac](https://github.com/szpaczyna/whoops/commit/75cc5ace2fae552f7ffa8d54f82925debf6da5be))


### Miscellaneous

* **ci:** publish release images to ghcr.io ([#53](https://github.com/szpaczyna/whoops/issues/53)) ([4477d12](https://github.com/szpaczyna/whoops/commit/4477d121918035a9d6aa492903a76da1c087464e))

## [1.3.4](https://github.com/szpaczyna/whoops/compare/v1.3.3...v1.3.4) (2026-11-18)


### Bug Fixes

* **api:** return JSON errors and use a rolling range window ([#41](https://github.com/szpaczyna/whoops/issues/41)) ([472566b](https://github.com/szpaczyna/whoops/commit/472566b803f52254530902a6c7866f8a13b14bce))
* **ci:** append Docker image link to release notes ([#39](https://github.com/szpaczyna/whoops/issues/39)) ([c89fade](https://github.com/szpaczyna/whoops/commit/c89fade29774ebcf190204dda4022e7bcf355701))
* **deploy:** point templates at the published image ([#42](https://github.com/szpaczyna/whoops/issues/42)) ([379ff75](https://github.com/szpaczyna/whoops/commit/379ff752b9e209ca35645b61976c16f685e8f147))
* **import:** report skipped records and requeue server errors ([#44](https://github.com/szpaczyna/whoops/issues/44)) ([3c79e03](https://github.com/szpaczyna/whoops/commit/3c79e03b77d9826e2f20fc807de8a2516035874c))
* mount the postgres 18 data directory and keep secrets out of images ([#48](https://github.com/szpaczyna/whoops/issues/48)) ([2b95d4b](https://github.com/szpaczyna/whoops/commit/2b95d4bc7ad1d4c0ef175df984f2804acc0f682d))
* return 400 from /schedule for malformed JSON input ([#49](https://github.com/szpaczyna/whoops/issues/49)) ([87a6f26](https://github.com/szpaczyna/whoops/commit/87a6f260e260fd052785eb7c8e4f517a10844a17))


### Miscellaneous

* **deps:** update mysql docker tag to v8.4 ([#45](https://github.com/szpaczyna/whoops/issues/45)) ([02cf577](https://github.com/szpaczyna/whoops/commit/02cf577530606e43bea6365da23ae91975a39543))


### CI/CD

* give each workflow only the token scope it uses ([#47](https://github.com/szpaczyna/whoops/issues/47)) ([095ee32](https://github.com/szpaczyna/whoops/commit/095ee3282008b6755cef2d4c13cadaa133511417))
* test schema migrations against PostgreSQL and MySQL ([#43](https://github.com/szpaczyna/whoops/issues/43)) ([bbfb285](https://github.com/szpaczyna/whoops/commit/bbfb2854153097d76c7d9ae4559c7a7bd349146e))

## [1.3.3](https://github.com/szpaczyna/whoops/compare/v1.3.2...v1.3.3) (2026-11-18)


### Bug Fixes

* apply import, auth and range audit fixes ([#38](https://github.com/szpaczyna/whoops/issues/38)) ([3abae03](https://github.com/szpaczyna/whoops/commit/3abae03cd0a6c25af5b86928ff386bf18624dcac))
* give the workout dashboard its own uid ([#34](https://github.com/szpaczyna/whoops/issues/34)) ([f1dcacf](https://github.com/szpaczyna/whoops/commit/f1dcacfabc64b55debbf48446e67e714e7bf7870))


### Miscellaneous

* **deps:** update dependency requests to v2.34.2 ([#30](https://github.com/szpaczyna/whoops/issues/30)) ([78bdf87](https://github.com/szpaczyna/whoops/commit/78bdf87c276d2bd3e6c7776d32c5fe73ede36851))
* **deps:** update dependency sqlalchemy to v2.1.9 ([#36](https://github.com/szpaczyna/whoops/issues/36)) ([957ae25](https://github.com/szpaczyna/whoops/commit/957ae25fb09cab49c713da32976b2128cba8a9cd))
* **deps:** update hadolint/hadolint-action action to v3.5.0 ([#37](https://github.com/szpaczyna/whoops/issues/37)) ([94f37c8](https://github.com/szpaczyna/whoops/commit/94f37c8d741fad255e7aa7baaf4be3b9db0efcf3))

## [1.3.2](https://github.com/szpaczyna/whoops/compare/v1.3.1...v1.3.2) (2026-11-17)


### Bug Fixes

* add timeouts to Whoop API requests ([#19](https://github.com/szpaczyna/whoops/issues/19)) ([0ef5eda](https://github.com/szpaczyna/whoops/commit/0ef5eda6b2a0797eec599ae8dd3325c725dc05e9))
* count rows instead of loading full tables on the index page ([#27](https://github.com/szpaczyna/whoops/issues/27)) ([a14db63](https://github.com/szpaczyna/whoops/commit/a14db631c629dc44b6bb4b32667d6bc7b6f4353b))
* log token restore and migration failures at startup ([#28](https://github.com/szpaczyna/whoops/issues/28)) ([05551d8](https://github.com/szpaczyna/whoops/commit/05551d8885e2d7df0ab6e3e00e38aff7b6c9d6d8))
* publish ports on localhost only in the compose template ([#20](https://github.com/szpaczyna/whoops/issues/20)) ([07f5665](https://github.com/szpaczyna/whoops/commit/07f5665cd2f324f0737483c8ffcc54bafe8c79ff))
* re-queue failed import tasks without retrying the worker ([#23](https://github.com/szpaczyna/whoops/issues/23)) ([9dd0146](https://github.com/szpaczyna/whoops/commit/9dd0146210d45fe2e5a9f50f6f1417c1cdb2484e))
* skip unscored sleeps and recoveries during import ([#18](https://github.com/szpaczyna/whoops/issues/18)) ([f876d7f](https://github.com/szpaczyna/whoops/commit/f876d7f3a1579711b63ec02340b34321dab82671))
* use a random single-use OAuth state ([#21](https://github.com/szpaczyna/whoops/issues/21)) ([4d33378](https://github.com/szpaczyna/whoops/commit/4d3337880c8beb69f1537fd2eac961f42cd85783))
* use Recreate strategy for the Kubernetes deployment ([#22](https://github.com/szpaczyna/whoops/issues/22)) ([9065f05](https://github.com/szpaczyna/whoops/commit/9065f05e7f4c1869f1c686c58fdbbc77d231e63a))


### Miscellaneous

* **deps:** update dependency apscheduler to v3.11.3 ([#10](https://github.com/szpaczyna/whoops/issues/10)) ([b8f4a33](https://github.com/szpaczyna/whoops/commit/b8f4a33ac81208f623bc623c5d822cc083881585))
* **deps:** update dependency cryptography to v50.0.2 ([#11](https://github.com/szpaczyna/whoops/issues/11)) ([ed1f4d1](https://github.com/szpaczyna/whoops/commit/ed1f4d1372b0424d0ceee0bb0716e82bb0d0acf6))
* **deps:** update dependency flask to v3.1.3 ([#13](https://github.com/szpaczyna/whoops/issues/13)) ([fa3c04d](https://github.com/szpaczyna/whoops/commit/fa3c04d9390e984b77b12330754ebc230dbdfb07))
* **deps:** update dependency flask-restful to v0.3.10 ([#14](https://github.com/szpaczyna/whoops/issues/14)) ([051b83c](https://github.com/szpaczyna/whoops/commit/051b83cfc32a8cdea823309ede3a6c9b12a5f30f))
* **deps:** update dependency psycopg2 to v2.9.13 ([#16](https://github.com/szpaczyna/whoops/issues/16)) ([08dc94c](https://github.com/szpaczyna/whoops/commit/08dc94c8a61eded40ef615877fa3fa3db742c67d))
* **deps:** update dependency pymysql to v1.2.4 ([#29](https://github.com/szpaczyna/whoops/issues/29)) ([20a5ab9](https://github.com/szpaczyna/whoops/commit/20a5ab97aec5de574256e890402545de1d684cc4))
* **deps:** update dependency requests to v2.33.0 [security] ([#33](https://github.com/szpaczyna/whoops/issues/33)) ([ebb5627](https://github.com/szpaczyna/whoops/commit/ebb5627d459860c8f1f155ba2b9fededac6acb74))
* remove unused export template ([#25](https://github.com/szpaczyna/whoops/issues/25)) ([9ad6899](https://github.com/szpaczyna/whoops/commit/9ad6899bffed76192d8055f31d37756debd9f360))


### Refactoring

* remove unused Whoop client methods ([#24](https://github.com/szpaczyna/whoops/issues/24)) ([94cd4c3](https://github.com/szpaczyna/whoops/commit/94cd4c3b341479c2cf35a171432ce57e9e4229a5))
* serve model routes from one REST resource ([#26](https://github.com/szpaczyna/whoops/issues/26)) ([37e3485](https://github.com/szpaczyna/whoops/commit/37e3485f4025e74c0ebcecd04db0e1fa13a9fe89))

## [1.3.1](https://github.com/szpaczyna/whoops/compare/v1.3.0...v1.3.1) (2026-11-16)


### Bug Fixes

* allow recoveries without spo2 and skip rows that violate constraints ([#15](https://github.com/szpaczyna/whoops/issues/15)) ([8eafe53](https://github.com/szpaczyna/whoops/commit/8eafe53efc7354688379041ba60839aab6e5695b))


### Miscellaneous

* ignore DL3018 for apk packages tracked by the base image ([cc60ac4](https://github.com/szpaczyna/whoops/commit/cc60ac49be5c35909b33c7248709f0e3455f4328))

## [1.3.0](https://github.com/szpaczyna/whoops/compare/v1.2.2...v1.3.0) (2026-11-16)


### Features

* fetch only the last INCREMENTAL_IMPORT_DAYS in the scheduled import, with limit=25 per page ([62184ed](https://github.com/szpaczyna/whoops/commit/62184ed271e696ef93e88a66861ff533ecba37cc))
* persist the daily import schedule and allow disabling it ([62184ed](https://github.com/szpaczyna/whoops/commit/62184ed271e696ef93e88a66861ff533ecba37cc))
* updated grafana dasbhoards ([c07d376](https://github.com/szpaczyna/whoops/commit/c07d37678118cd32825558304799b06091a8ba40))


### Bug Fixes

* disable docker build on push to main ([4e80d7d](https://github.com/szpaczyna/whoops/commit/4e80d7d3e57f8d2cf1b0b9f52649b1a0f7035151))
* upsert imported records and refresh token before expiry ([#9](https://github.com/szpaczyna/whoops/issues/9)) ([62184ed](https://github.com/szpaczyna/whoops/commit/62184ed271e696ef93e88a66861ff533ecba37cc))


### Miscellaneous

* upgrade setup python to v7 ([d152d12](https://github.com/szpaczyna/whoops/commit/d152d1205d1987cc35915f5695e923249bb7ebea))


### Documentation

* align kubernetes example with the helm chart ([62184ed](https://github.com/szpaczyna/whoops/commit/62184ed271e696ef93e88a66861ff533ecba37cc))

## [1.2.2](https://github.com/szpaczyna/whoops/compare/v1.2.1...v1.2.2) (2026-10-31)


### Bug Fixes

* simplify release edit note in release workflow ([3b7de61](https://github.com/szpaczyna/whoops/commit/3b7de61c4b15c1796747c5b9d3337f766023e157))


### CI/CD

* build versioned image in release workflow ([2f53449](https://github.com/szpaczyna/whoops/commit/2f53449060761ca09a6270313f2464282b6b8f6c))
* update actions, build-only on main, add linting ([#7](https://github.com/szpaczyna/whoops/issues/7)) ([0972574](https://github.com/szpaczyna/whoops/commit/0972574fa4c324ea0e96c5f34e5b2430691626d6))

## [1.2.1](https://github.com/szpaczyna/whoops/compare/v1.2.0...v1.2.1) (2026-10-31)


### Bug Fixes

* register WhoopToken model before create_all ([f6dbd5f](https://github.com/szpaczyna/whoops/commit/f6dbd5f378a5379f24680f391f499dcb72c010d2))
* remove stray EOF from workflow file ([4c10567](https://github.com/szpaczyna/whoops/commit/4c10567e33ea3da0a1c5a2258cc4831d2ce14529))
* simplify release edit note to single line ([8eb1eb4](https://github.com/szpaczyna/whoops/commit/8eb1eb4b24aa46ba933f154ffbf3ac965cd173db))


### CI/CD

* automate semver releases and Docker image builds ([6e20c8f](https://github.com/szpaczyna/whoops/commit/6e20c8ff5a3d8c01dcf6e0089628a1df78e4cb3c))
* automate semver releases and Docker image builds ([8c750ca](https://github.com/szpaczyna/whoops/commit/8c750ca756ed2c8d2a6240cf7a777d876ed565d9))
* restore full docker build workflow with release link ([7044b83](https://github.com/szpaczyna/whoops/commit/7044b83ad81c576c85c451e441acb3c453e5ad52))
* simplify docker build workflow for testing ([1b18bef](https://github.com/szpaczyna/whoops/commit/1b18bef6f0a92426682a3333878cb9fb69acf2c4))
* tag images with semver on tag pushes ([c6b51f2](https://github.com/szpaczyna/whoops/commit/c6b51f22236ade12cfbec62e98f60a0c5b7da3e7))
* trigger docker build ([58a867f](https://github.com/szpaczyna/whoops/commit/58a867fa364f3d33ef1bbe15bca89a5efa9f079b))
