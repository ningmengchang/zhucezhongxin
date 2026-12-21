
    window.onload = function () {
        // Begin Swagger UI call region
        const ui = SwaggerUIBundle({
            spec: {
                "openapi": "3.0.1", "info": {
                    "title": "BMS动态数据接口 按电池类型",
                    "description": "\n\n## 调用说明\n\n保留标准路径和消息头。使用标准登录响应body.token，在Authorize中填写Token原文，不加Bearer。服务地址为占位，启用后替换为对接方提供的网关地址。\nitData每项对应一个systemSn；最多500项。消息重试须保持msgid、uuid、sendDt和全部内容不变，新快照使用新msgid。\n\n## 必填与选填\n\n表中必填是客户数据准备要求。标为“使用后”的项在电池开始使用后必填，之前选填；标为“可取得时”的项在可取得时必填，确实不可取得可省略。条件不适用不要求填报或展示。\nSchema只强制传输字段存在；已提供的BMS对象仍须符合官方子字段类型和结构。\nEVB、LMT、IND为三类官方类别；固定式储能与其他工业场景属于IND，示例名称不作为请求类别字段。\n\n## EVB 电动汽车电池\n\n| 接口字段 | 中文含义 | 结构与单位 | 必填或选填 | 适用说明 |\n| --- | --- | --- | --- | --- |\n| `stateOfCertifiedEnergy` | 认证能源状态 SOCE | 数值对象 / % | 必填 | 当前健康状态数据 |\n| `stateOfChargeHistogram` | 荷电状态分布 | 直方图数组 / 区间 %；时长 h | 必填（使用后） | 电池开始使用后；之前选填 |\n| `numberOfChargingCycles` | 充电循环次数 | 整数数组 / 次 | 必填（使用后） | 电池开始使用后；之前选填 |\n| `numberOfDischargingCycles` | 放电循环次数 | 整数数组 / 次 | 必填（使用后） | 电池开始使用后；之前选填 |\n| `environmentalConditionHistogramSet` | 环境条件及温度分布 | 直方图集合 / 温度 °C；时长 h | 必填（使用后） | 电池开始使用后；之前选填 |\n| `negativeEvents` | 事故信息 | 多语言对象 / 文本 | 必填（使用后） | 电池开始使用后；之前选填 |\n\n## LMT 轻型交通工具电池\n\n| 接口字段 | 中文含义 | 结构与单位 | 必填或选填 | 适用说明 |\n| --- | --- | --- | --- | --- |\n| `remainingCapacity` | 剩余容量 | 数值对象 / Ah | 必填 | 当前健康状态数据 |\n| `remainingPowerCapability` | 剩余功率 | 数值对象 / W | 必填（可取得时） | 可取得时须提供；确实不可取得可省略 |\n| `remainingRoundTripEfficiency` | 剩余往返能效 | 数值对象 / % | 必填（可取得时） | 可取得时须提供；确实不可取得可省略 |\n| `selfDischargingRateSet` | 自放电率变化 | 记录对象 / 时间及年度下降百分比 | 必填（可取得时） | 可取得时须提供；确实不可取得可省略 |\n| `ohmicResistance` | 当前欧姆内阻 | 数值对象 / Ω | 必填（可取得时） | 可取得时须提供；确实不可取得可省略 |\n| `stateOfChargeHistogram` | 荷电状态分布 | 直方图数组 / 区间 %；时长 h | 必填（使用后） | 电池开始使用后；之前选填 |\n| `numberOfChargingCycles` | 充电循环次数 | 整数数组 / 次 | 必填（使用后） | 电池开始使用后；之前选填 |\n| `numberOfDischargingCycles` | 放电循环次数 | 整数数组 / 次 | 必填（使用后） | 电池开始使用后；之前选填 |\n| `environmentalConditionHistogramSet` | 环境条件及温度分布 | 直方图集合 / 温度 °C；时长 h | 必填（使用后） | 电池开始使用后；之前选填 |\n| `negativeEvents` | 事故信息 | 多语言对象 / 文本 | 必填（使用后） | 电池开始使用后；之前选填 |\n\n## IND 工业电池\n\n| 接口字段 | 中文含义 | 结构与单位 | 必填或选填 | 适用说明 |\n| --- | --- | --- | --- | --- |\n| `remainingCapacity` | 剩余容量 | 数值对象 / Ah | 必填 | 仅配备BMS的固定式储能；当前健康状态数据 |\n| `remainingPowerCapability` | 剩余功率 | 数值对象 / W | 必填（可取得时） | 仅配备BMS的固定式储能；可取得时须提供；确实不可取得可省略 |\n| `remainingRoundTripEfficiency` | 剩余往返能效 | 数值对象 / % | 必填（可取得时） | 仅配备BMS的固定式储能；可取得时须提供；确实不可取得可省略 |\n| `selfDischargingRateSet` | 自放电率变化 | 记录对象 / 时间及年度下降百分比 | 必填（可取得时） | 仅配备BMS的固定式储能；可取得时须提供；确实不可取得可省略 |\n| `ohmicResistance` | 当前欧姆内阻 | 数值对象 / Ω | 必填（可取得时） | 仅配备BMS的固定式储能；可取得时须提供；确实不可取得可省略 |\n| `stateOfChargeHistogram` | 荷电状态分布 | 直方图数组 / 区间 %；时长 h | 必填（使用后） | 电池开始使用后；之前选填 |\n| `numberOfChargingCycles` | 充电循环次数 | 整数数组 / 次 | 必填（使用后） | 电池开始使用后；之前选填 |\n| `numberOfDischargingCycles` | 放电循环次数 | 整数数组 / 次 | 必填（使用后） | 电池开始使用后；之前选填 |\n| `environmentalConditionHistogramSet` | 环境条件及温度分布 | 直方图集合 / 温度 °C；时长 h | 必填（使用后） | 电池开始使用后；之前选填 |\n| `negativeEvents` | 事故信息 | 多语言对象 / 文本 | 必填（使用后） | 电池开始使用后；之前选填 |\n\n## 结构与单位\n\n单位使用官方measurement-unit完整URI。SOC与温度为直方图，保留区间及持续小时数；示例不规定24小时上报周期。\nselfDischargingRateSet按时间与年度下降百分比表达；recordedTime带时区。numberOfChargingCycles和numberOfDischargingCycles分别提供，数组下标不代表pack。negativeEvents为多语言事故描述。\nHTTP 200仍须检查bcInfo.type与etReturn[].msgty。S为成功，E为失败，zwmsUuid对应systemSn。",
                    "version": "1.0.0-draft"
                }, "tags": [{"name": "BMS动态数据"}], "paths": {
                    "/open-api/dpp-platform/sync-bms/bms-infov/v4.0": {
                        "post": {
                            "summary": "同步BMS动态数据",
                            "deprecated": false,
                            "description": "根据SN归属选择适用字段，EVB/LMT/IND字段表见文档上方；请求示例下拉框提供EVB、LMT、IND固定式储能和IND其他工业场景。分类提供要求仅说明，不强制指标存在。",
                            "operationId": "syncBmsByBatteryCategory",
                            "tags": ["BMS动态数据"],
                            "parameters": [],
                            "requestBody": {
                                "content": {
                                    "application/json": {
                                        "schema": {"$ref": "#/components/schemas/BmsSyncRequest"}, "examples": {
                                            "EVB": {
                                                "value": {
                                                    "bcInfo": {
                                                        "bustyp": "STANDARD_SYNC",
                                                        "ifid": "DPP_STANDARD_008",
                                                        "ifname": "BMS动态数据同步",
                                                        "msgid": "BMS-V4-DEMO-1",
                                                        "sender": "SENDER_FROM_DPP",
                                                        "receiver": "DPP",
                                                        "sendDt": "2026-11-20 08:05:00",
                                                        "uuid": "550e8400-e29b-41d4-a716-446655440000"
                                                    }, "itData": [{
                                                        "systemSn": "DEMO-EV-001",
                                                        "stateOfCertifiedEnergy": {
                                                            "unit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#percent",
                                                            "value": 95.2
                                                        },
                                                        "stateOfChargeHistogram": [{
                                                            "binRangeUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#percent",
                                                            "binValueUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#hour",
                                                            "bin": [{
                                                                "lowerBound": 0,
                                                                "upperBound": 50,
                                                                "binValue": 8
                                                            }, {"lowerBound": 50, "upperBound": 100, "binValue": 16}]
                                                        }],
                                                        "numberOfChargingCycles": [120],
                                                        "numberOfDischargingCycles": [119],
                                                        "environmentalConditionHistogramSet": {
                                                            "environmentalConditionHistogram": [{
                                                                "binRangeUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#degreeCelsius",
                                                                "binValueUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#hour",
                                                                "bin": [{
                                                                    "lowerBound": -10,
                                                                    "upperBound": 25,
                                                                    "binValue": 8
                                                                }, {
                                                                    "lowerBound": 25,
                                                                    "upperBound": 60,
                                                                    "binValue": 16
                                                                }],
                                                                "observedCharacteristic": "https://repository.product-passport.ec.europa.eu/core/vocabs/observed-characteristic#temperature"
                                                            }]
                                                        },
                                                        "negativeEvents": {
                                                            "en-GB": "No accidents recorded",
                                                            "zh-CN": "无事故记录"
                                                        }
                                                    }]
                                                }, "summary": "EVB 电动汽车电池"
                                            }, "LMT": {
                                                "value": {
                                                    "bcInfo": {
                                                        "bustyp": "STANDARD_SYNC",
                                                        "ifid": "DPP_STANDARD_008",
                                                        "ifname": "BMS动态数据同步",
                                                        "msgid": "BMS-V4-DEMO-2",
                                                        "sender": "SENDER_FROM_DPP",
                                                        "receiver": "DPP",
                                                        "sendDt": "2026-11-20 08:05:00",
                                                        "uuid": "550e8400-e29b-41d4-a716-446655440001"
                                                    }, "itData": [{
                                                        "systemSn": "DEMO-LMT-001",
                                                        "remainingCapacity": {
                                                            "unit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#ampereHour",
                                                            "value": 45.5
                                                        },
                                                        "remainingPowerCapability": {
                                                            "unit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#watt",
                                                            "value": 60000
                                                        },
                                                        "remainingRoundTripEfficiency": {
                                                            "unit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#percent",
                                                            "value": 92.5
                                                        },
                                                        "selfDischargingRateSet": {
                                                            "selfDischargingRate": [{
                                                                "unit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#percent",
                                                                "value": 0.2
                                                            }], "recordedTime": "2026-11-20T00:00:00Z"
                                                        },
                                                        "ohmicResistance": {
                                                            "unit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#ohm",
                                                            "value": 0.005
                                                        },
                                                        "stateOfChargeHistogram": [{
                                                            "binRangeUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#percent",
                                                            "binValueUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#hour",
                                                            "bin": [{
                                                                "lowerBound": 0,
                                                                "upperBound": 50,
                                                                "binValue": 8
                                                            }, {"lowerBound": 50, "upperBound": 100, "binValue": 16}]
                                                        }],
                                                        "numberOfChargingCycles": [120],
                                                        "numberOfDischargingCycles": [119],
                                                        "environmentalConditionHistogramSet": {
                                                            "environmentalConditionHistogram": [{
                                                                "binRangeUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#degreeCelsius",
                                                                "binValueUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#hour",
                                                                "bin": [{
                                                                    "lowerBound": -10,
                                                                    "upperBound": 25,
                                                                    "binValue": 8
                                                                }, {
                                                                    "lowerBound": 25,
                                                                    "upperBound": 60,
                                                                    "binValue": 16
                                                                }],
                                                                "observedCharacteristic": "https://repository.product-passport.ec.europa.eu/core/vocabs/observed-characteristic#temperature"
                                                            }]
                                                        },
                                                        "negativeEvents": {
                                                            "en-GB": "No accidents recorded",
                                                            "zh-CN": "无事故记录"
                                                        }
                                                    }]
                                                }, "summary": "LMT 轻型交通工具电池"
                                            }, "IND-BESS": {
                                                "value": {
                                                    "bcInfo": {
                                                        "bustyp": "STANDARD_SYNC",
                                                        "ifid": "DPP_STANDARD_008",
                                                        "ifname": "BMS动态数据同步",
                                                        "msgid": "BMS-V4-DEMO-4",
                                                        "sender": "SENDER_FROM_DPP",
                                                        "receiver": "DPP",
                                                        "sendDt": "2026-11-20 08:05:00",
                                                        "uuid": "550e8400-e29b-41d4-a716-446655440003"
                                                    }, "itData": [{
                                                        "systemSn": "DEMO-IND-BESS-001",
                                                        "remainingCapacity": {
                                                            "unit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#ampereHour",
                                                            "value": 45.5
                                                        },
                                                        "remainingPowerCapability": {
                                                            "unit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#watt",
                                                            "value": 60000
                                                        },
                                                        "remainingRoundTripEfficiency": {
                                                            "unit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#percent",
                                                            "value": 92.5
                                                        },
                                                        "selfDischargingRateSet": {
                                                            "selfDischargingRate": [{
                                                                "unit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#percent",
                                                                "value": 0.2
                                                            }], "recordedTime": "2026-11-20T00:00:00Z"
                                                        },
                                                        "ohmicResistance": {
                                                            "unit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#ohm",
                                                            "value": 0.005
                                                        },
                                                        "stateOfChargeHistogram": [{
                                                            "binRangeUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#percent",
                                                            "binValueUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#hour",
                                                            "bin": [{
                                                                "lowerBound": 0,
                                                                "upperBound": 50,
                                                                "binValue": 8
                                                            }, {"lowerBound": 50, "upperBound": 100, "binValue": 16}]
                                                        }],
                                                        "numberOfChargingCycles": [120],
                                                        "numberOfDischargingCycles": [119],
                                                        "environmentalConditionHistogramSet": {
                                                            "environmentalConditionHistogram": [{
                                                                "binRangeUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#degreeCelsius",
                                                                "binValueUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#hour",
                                                                "bin": [{
                                                                    "lowerBound": -10,
                                                                    "upperBound": 25,
                                                                    "binValue": 8
                                                                }, {
                                                                    "lowerBound": 25,
                                                                    "upperBound": 60,
                                                                    "binValue": 16
                                                                }],
                                                                "observedCharacteristic": "https://repository.product-passport.ec.europa.eu/core/vocabs/observed-characteristic#temperature"
                                                            }]
                                                        },
                                                        "negativeEvents": {
                                                            "en-GB": "No accidents recorded",
                                                            "zh-CN": "无事故记录"
                                                        }
                                                    }]
                                                }, "summary": "IND 配备BMS的固定式储能"
                                            }, "IND-other": {
                                                "value": {
                                                    "bcInfo": {
                                                        "bustyp": "STANDARD_SYNC",
                                                        "ifid": "DPP_STANDARD_008",
                                                        "ifname": "BMS动态数据同步",
                                                        "msgid": "BMS-V4-DEMO-3",
                                                        "sender": "SENDER_FROM_DPP",
                                                        "receiver": "DPP",
                                                        "sendDt": "2026-11-20 08:05:00",
                                                        "uuid": "550e8400-e29b-41d4-a716-446655440002"
                                                    }, "itData": [{
                                                        "systemSn": "DEMO-IND-other-001",
                                                        "stateOfChargeHistogram": [{
                                                            "binRangeUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#percent",
                                                            "binValueUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#hour",
                                                            "bin": [{
                                                                "lowerBound": 0,
                                                                "upperBound": 50,
                                                                "binValue": 8
                                                            }, {"lowerBound": 50, "upperBound": 100, "binValue": 16}]
                                                        }],
                                                        "numberOfChargingCycles": [120],
                                                        "numberOfDischargingCycles": [119],
                                                        "environmentalConditionHistogramSet": {
                                                            "environmentalConditionHistogram": [{
                                                                "binRangeUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#degreeCelsius",
                                                                "binValueUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#hour",
                                                                "bin": [{
                                                                    "lowerBound": -10,
                                                                    "upperBound": 25,
                                                                    "binValue": 8
                                                                }, {
                                                                    "lowerBound": 25,
                                                                    "upperBound": 60,
                                                                    "binValue": 16
                                                                }],
                                                                "observedCharacteristic": "https://repository.product-passport.ec.europa.eu/core/vocabs/observed-characteristic#temperature"
                                                            }]
                                                        },
                                                        "negativeEvents": {
                                                            "en-GB": "No accidents recorded",
                                                            "zh-CN": "无事故记录"
                                                        }
                                                    }]
                                                }, "summary": "IND 其他工业场景"
                                            }
                                        }
                                    }
                                }, "required": true
                            },
                            "responses": {
                                "200": {
                                    "description": "处理完成；检查整批及逐条回执。partialSuccess 示例对应两条请求。",
                                    "content": {
                                        "application/json": {
                                            "schema": {"$ref": "#/components/schemas/BmsResponse"},
                                            "examples": {
                                                "success": {
                                                    "summary": "success",
                                                    "value": {
                                                        "bcInfo": {
                                                            "bustyp": "STANDARD_SYNC",
                                                            "ifid": "DPP_STANDARD_008",
                                                            "ifname": "BMS动态数据同步",
                                                            "msgid": "BMS-V4-DEMO-1",
                                                            "sender": "DPP",
                                                            "receiver": "SENDER_FROM_DPP",
                                                            "sendDt": "2026-11-20 08:05:01",
                                                            "uuid": "550e8400-e29b-41d4-a716-446655440000",
                                                            "type": "S",
                                                            "msg": "同步成功，共1条"
                                                        },
                                                        "etReturn": [{
                                                            "zwmsUuid": "DEMO-EV-001",
                                                            "msgty": "S",
                                                            "msgtx": "同步成功",
                                                            "mblnr": null,
                                                            "mjahr": null
                                                        }]
                                                    }
                                                },
                                                "partialSuccess": {
                                                    "summary": "partialSuccess",
                                                    "value": {
                                                        "bcInfo": {
                                                            "bustyp": "STANDARD_SYNC",
                                                            "ifid": "DPP_STANDARD_008",
                                                            "ifname": "BMS动态数据同步",
                                                            "msgid": "BMS-V4-DEMO-1",
                                                            "sender": "DPP",
                                                            "receiver": "SENDER_FROM_DPP",
                                                            "sendDt": "2026-11-20 08:05:01",
                                                            "uuid": "550e8400-e29b-41d4-a716-446655440000",
                                                            "type": "E",
                                                            "msg": "部分同步失败，成功 1 条，失败 1 条"
                                                        },
                                                        "etReturn": [{
                                                            "zwmsUuid": "DEMO-EV-001",
                                                            "msgty": "S",
                                                            "msgtx": "同步成功",
                                                            "mblnr": null,
                                                            "mjahr": null
                                                        }, {
                                                            "zwmsUuid": "DEMO-EV-002",
                                                            "msgty": "E",
                                                            "msgtx": "stateOfChargeHistogram必须为数组",
                                                            "mblnr": null,
                                                            "mjahr": null
                                                        }]
                                                    }
                                                }
                                            }
                                        }
                                    },
                                    "headers": {}
                                },
                                "400": {
                                    "description": "JSON/整批报文格式或合同不合法。",
                                    "content": {
                                        "application/json": {
                                            "schema": {"$ref": "#/components/schemas/SyncError"},
                                            "examples": {
                                                "error": {
                                                    "summary": "error",
                                                    "value": {
                                                        "bcInfo": {"type": "E", "msg": "请求JSON格式不正确"},
                                                        "etReturn": []
                                                    }
                                                }
                                            }
                                        }
                                    },
                                    "headers": {}
                                },
                                "401": {
                                    "description": "鉴权失败（包括凭据失效、权限/发送方不匹配、禁止的请求头等）。",
                                    "content": {
                                        "application/json": {
                                            "schema": {"$ref": "#/components/schemas/Unauthorized"},
                                            "examples": {
                                                "rejected": {
                                                    "summary": "rejected",
                                                    "value": {
                                                        "code": -7003,
                                                        "success": false,
                                                        "message": "没有通过权限验证",
                                                        "body": null
                                                    }
                                                }
                                            }
                                        }
                                    },
                                    "headers": {}
                                },
                                "409": {
                                    "description": "相同 sender 和 msgid 对应不同内容；不得把修改后的报文当作原样重试。",
                                    "content": {
                                        "application/json": {
                                            "schema": {"$ref": "#/components/schemas/SyncError"},
                                            "examples": {
                                                "error": {
                                                    "summary": "error",
                                                    "value": {
                                                        "bcInfo": {
                                                            "type": "E",
                                                            "msg": "相同sender和msgid的请求内容冲突"
                                                        }, "etReturn": []
                                                    }
                                                }
                                            }
                                        }
                                    },
                                    "headers": {}
                                },
                                "503": {
                                    "description": "处理暂不可用；可能已有部分条目提交。保留原消息号及整个报文重试。",
                                    "content": {
                                        "application/json": {
                                            "schema": {"$ref": "#/components/schemas/SyncError"},
                                            "examples": {
                                                "error": {
                                                    "summary": "error",
                                                    "value": {
                                                        "bcInfo": {
                                                            "type": "E",
                                                            "msg": "同步暂不可用，保留原消息编号和内容重试"
                                                        }, "etReturn": []
                                                    }
                                                }
                                            }
                                        }
                                    },
                                    "headers": {}
                                }
                            },
                            "security": [{"TokenHeader1": []}]
                        }
                    }
                }, "components": {
                    "schemas": {
                        "ReceiptHeader": {
                            "type": "object",
                            "additionalProperties": false,
                            "properties": {
                                "bustyp": {
                                    "type": "string",
                                    "description": "固定 STANDARD_SYNC",
                                    "minLength": 1,
                                    "pattern": "\\S",
                                    "enum": ["STANDARD_SYNC"]
                                },
                                "ifid": {
                                    "type": "string",
                                    "description": "固定 DPP_STANDARD_008",
                                    "minLength": 1,
                                    "pattern": "\\S",
                                    "enum": ["DPP_STANDARD_008"]
                                },
                                "ifname": {
                                    "type": "string",
                                    "description": "接口名称，如 BMS动态数据同步",
                                    "minLength": 1,
                                    "pattern": "\\S"
                                },
                                "msgid": {
                                    "type": "string",
                                    "description": "发送方内消息编号；原样重试保持不变，内容改变必须换新编号。",
                                    "minLength": 1,
                                    "pattern": "\\S"
                                },
                                "sender": {"type": "string", "description": "响应发送方，固定 DPP", "enum": ["DPP"]},
                                "receiver": {"type": "string", "description": "请求的 sender"},
                                "sendDt": {
                                    "type": "string",
                                    "description": "yyyy-MM-dd HH:mm:ss；必须为有效日期，时区由双方确认，不是 ISO 8601。",
                                    "minLength": 1,
                                    "pattern": "^\\d{4}-\\d{2}-\\d{2} \\d{2}:\\d{2}:\\d{2}$"
                                },
                                "uuid": {
                                    "type": "string",
                                    "description": "标准 UUID 文本，原样重试保持不变。",
                                    "minLength": 1,
                                    "pattern": "\\S",
                                    "format": "uuid"
                                },
                                "resendId": {
                                    "type": "string",
                                    "description": "可选扩展字符串；不替代 msgid 的幂等语义。",
                                    "nullable": true
                                },
                                "text1": {
                                    "type": "string",
                                    "description": "可选扩展字符串；不替代 msgid 的幂等语义。",
                                    "nullable": true
                                },
                                "text2": {
                                    "type": "string",
                                    "description": "可选扩展字符串；不替代 msgid 的幂等语义。",
                                    "nullable": true
                                },
                                "text3": {
                                    "type": "string",
                                    "description": "可选扩展字符串；不替代 msgid 的幂等语义。",
                                    "nullable": true
                                },
                                "text4": {
                                    "type": "string",
                                    "description": "可选扩展字符串；不替代 msgid 的幂等语义。",
                                    "nullable": true
                                },
                                "text5": {
                                    "type": "string",
                                    "description": "可选扩展字符串；不替代 msgid 的幂等语义。",
                                    "nullable": true
                                },
                                "type": {
                                    "type": "string",
                                    "description": "整批处理结果；E 可能部分成功。",
                                    "enum": ["S", "E"]
                                },
                                "msg": {"type": "string", "description": "处理汇总说明"}
                            },
                            "required": ["bustyp", "ifid", "ifname", "msgid", "sender", "receiver", "sendDt", "uuid", "type", "msg"]
                        },
                        "ItemReceipt": {
                            "type": "object",
                            "additionalProperties": false,
                            "properties": {
                                "zwmsUuid": {
                                    "type": "string",
                                    "description": "本条请求 systemSn；非法数据项可能为空。"
                                },
                                "msgty": {
                                    "type": "string",
                                    "description": "S=成功，E=失败；必须逐条检查。",
                                    "enum": ["S", "E"]
                                },
                                "msgtx": {"type": "string", "description": "处理说明；没有稳定的逐条数字错误码。"},
                                "mblnr": {
                                    "type": "string",
                                    "description": "兼容回执字段；当前返回 null。",
                                    "nullable": true
                                },
                                "mjahr": {
                                    "type": "string",
                                    "description": "兼容回执字段；当前返回 null。",
                                    "nullable": true
                                }
                            },
                            "required": ["zwmsUuid", "msgty", "msgtx", "mblnr", "mjahr"]
                        },
                        "BmsResponse": {
                            "type": "object",
                            "additionalProperties": false,
                            "properties": {
                                "bcInfo": {"$ref": "#/components/schemas/ReceiptHeader"},
                                "etReturn": {"type": "array", "items": {"$ref": "#/components/schemas/ItemReceipt"}}
                            },
                            "required": ["bcInfo", "etReturn"]
                        },
                        "Unauthorized": {
                            "type": "object",
                            "additionalProperties": false,
                            "properties": {
                                "code": {"type": "integer", "enum": [-7003]},
                                "success": {"type": "boolean", "enum": [false]},
                                "message": {"type": "string", "description": "没有通过权限验证"},
                                "body": {
                                    "type": "object",
                                    "description": "返回 null",
                                    "properties": {},
                                    "nullable": true
                                }
                            },
                            "required": ["code", "success", "message", "body"]
                        },
                        "SyncError": {
                            "type": "object",
                            "additionalProperties": false,
                            "properties": {
                                "bcInfo": {
                                    "type": "object",
                                    "additionalProperties": false,
                                    "properties": {
                                        "type": {"type": "string", "description": "失败", "enum": ["E"]},
                                        "msg": {"type": "string", "description": "失败原因"}
                                    },
                                    "required": ["type", "msg"]
                                },
                                "etReturn": {
                                    "type": "array",
                                    "items": {"$ref": "#/components/schemas/ItemReceipt"},
                                    "maxItems": 0
                                }
                            },
                            "required": ["bcInfo", "etReturn"]
                        },
                        "BmsRecord": {
                            "type": "object",
                            "properties": {
                                "systemSn": {
                                    "type": "string",
                                    "description": "本接口路由字段，非欧盟语义字段；唯一定位租户内的一本电池护照。",
                                    "minLength": 1,
                                    "maxLength": 255,
                                    "pattern": "\\S"
                                },
                                "remainingCapacity": {
                                    "type": "object",
                                    "properties": {
                                        "unit": {
                                            "type": "string",
                                            "minLength": 1,
                                            "pattern": "^https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#[a-zA-Z0-9_-]+$"
                                        }, "value": {"type": "number"}
                                    },
                                    "required": ["unit", "value"],
                                    "additionalProperties": false,
                                    "description": "剩余容量；数值对象 / Ah。\n\nEVB：不适用，不填报。\n\nLMT：必填；当前健康状态数据。\n\nIND：必填；仅配备BMS的固定式储能；当前健康状态数据。\n\n此处必填/选填仅为客户填报说明，不新增接收存在性校验；未取得数据不得伪造为0。",
                                    "example": {
                                        "unit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#ampereHour",
                                        "value": 45.5
                                    }
                                },
                                "stateOfCertifiedEnergy": {
                                    "type": "object",
                                    "properties": {
                                        "unit": {
                                            "type": "string",
                                            "minLength": 1,
                                            "pattern": "^https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#[a-zA-Z0-9_-]+$"
                                        }, "value": {"type": "number"}
                                    },
                                    "required": ["unit", "value"],
                                    "additionalProperties": false,
                                    "description": "认证能源状态 SOCE；数值对象 / %。\n\nEVB：必填；当前健康状态数据。\n\nLMT：不适用，不填报。\n\nIND：不适用，不填报。\n\n此处必填/选填仅为客户填报说明，不新增接收存在性校验；未取得数据不得伪造为0。",
                                    "example": {
                                        "unit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#percent",
                                        "value": 95.2
                                    }
                                },
                                "stateOfChargeHistogram": {
                                    "type": "array",
                                    "minItems": 1,
                                    "items": {
                                        "type": "object",
                                        "properties": {
                                            "binRangeUnit": {
                                                "type": "string",
                                                "minLength": 1,
                                                "pattern": "^https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#[a-zA-Z0-9_-]+$"
                                            },
                                            "binValueUnit": {
                                                "type": "string",
                                                "minLength": 1,
                                                "pattern": "^https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#[a-zA-Z0-9_-]+$"
                                            },
                                            "bin": {
                                                "type": "array",
                                                "minItems": 1,
                                                "items": {
                                                    "type": "object",
                                                    "properties": {
                                                        "lowerBound": {"type": "number"},
                                                        "upperBound": {"type": "number"},
                                                        "binValue": {"type": "number", "minimum": 0}
                                                    },
                                                    "required": ["lowerBound", "upperBound", "binValue"]
                                                }
                                            }
                                        },
                                        "required": ["binRangeUnit", "binValueUnit", "bin"]
                                    },
                                    "description": "荷电状态分布；直方图数组 / 区间 %；时长 h。\n\nEVB：必填（使用后）；电池开始使用后；之前选填。\n\nLMT：必填（使用后）；电池开始使用后；之前选填。\n\nIND：必填（使用后）；电池开始使用后；之前选填。\n\n此处必填/选填仅为客户填报说明，不新增接收存在性校验；未取得数据不得伪造为0。",
                                    "example": [{
                                        "binRangeUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#percent",
                                        "binValueUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#hour",
                                        "bin": [{"lowerBound": 0, "upperBound": 50, "binValue": 8}, {
                                            "lowerBound": 50,
                                            "upperBound": 100,
                                            "binValue": 16
                                        }]
                                    }]
                                },
                                "remainingPowerCapability": {
                                    "type": "object",
                                    "properties": {
                                        "unit": {
                                            "type": "string",
                                            "minLength": 1,
                                            "pattern": "^https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#[a-zA-Z0-9_-]+$"
                                        }, "value": {"type": "number"}
                                    },
                                    "required": ["unit", "value"],
                                    "additionalProperties": false,
                                    "description": "剩余功率；数值对象 / W。\n\nEVB：不适用，不填报。\n\nLMT：必填（可取得时）；可取得时须提供；确实不可取得可省略。\n\nIND：必填（可取得时）；仅配备BMS的固定式储能；可取得时须提供；确实不可取得可省略。\n\n此处必填/选填仅为客户填报说明，不新增接收存在性校验；未取得数据不得伪造为0。",
                                    "example": {
                                        "unit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#watt",
                                        "value": 60000
                                    }
                                },
                                "remainingRoundTripEfficiency": {
                                    "type": "object",
                                    "properties": {
                                        "unit": {
                                            "type": "string",
                                            "minLength": 1,
                                            "pattern": "^https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#[a-zA-Z0-9_-]+$"
                                        }, "value": {"type": "number"}
                                    },
                                    "required": ["unit", "value"],
                                    "additionalProperties": false,
                                    "description": "剩余往返能效；数值对象 / %。\n\nEVB：不适用，不填报。\n\nLMT：必填（可取得时）；可取得时须提供；确实不可取得可省略。\n\nIND：必填（可取得时）；仅配备BMS的固定式储能；可取得时须提供；确实不可取得可省略。\n\n此处必填/选填仅为客户填报说明，不新增接收存在性校验；未取得数据不得伪造为0。",
                                    "example": {
                                        "unit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#percent",
                                        "value": 92.5
                                    }
                                },
                                "selfDischargingRateSet": {
                                    "type": "object",
                                    "properties": {
                                        "selfDischargingRate": {
                                            "type": "array",
                                            "minItems": 1,
                                            "items": {
                                                "type": "object",
                                                "properties": {
                                                    "unit": {
                                                        "type": "string",
                                                        "minLength": 1,
                                                        "pattern": "^https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#[a-zA-Z0-9_-]+$"
                                                    }, "value": {"type": "number"}
                                                },
                                                "required": ["unit", "value"],
                                                "additionalProperties": false
                                            }
                                        }, "recordedTime": {"type": "string", "format": "date-time"}
                                    },
                                    "required": ["selfDischargingRate", "recordedTime"],
                                    "description": "自放电率变化；记录对象 / 时间及年度下降百分比。\n\nEVB：不适用，不填报。\n\nLMT：必填（可取得时）；可取得时须提供；确实不可取得可省略。\n\nIND：必填（可取得时）；仅配备BMS的固定式储能；可取得时须提供；确实不可取得可省略。\n\n此处必填/选填仅为客户填报说明，不新增接收存在性校验；未取得数据不得伪造为0。",
                                    "example": {
                                        "selfDischargingRate": [{
                                            "unit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#percent",
                                            "value": 0.2
                                        }], "recordedTime": "2026-11-20T00:00:00Z"
                                    }
                                },
                                "ohmicResistance": {
                                    "type": "object",
                                    "properties": {
                                        "unit": {
                                            "type": "string",
                                            "minLength": 1,
                                            "pattern": "^https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#[a-zA-Z0-9_-]+$"
                                        }, "value": {"type": "number"}
                                    },
                                    "required": ["unit", "value"],
                                    "additionalProperties": false,
                                    "description": "当前欧姆内阻；数值对象 / Ω。\n\nEVB：不适用，不填报。\n\nLMT：必填（可取得时）；可取得时须提供；确实不可取得可省略。\n\nIND：必填（可取得时）；仅配备BMS的固定式储能；可取得时须提供；确实不可取得可省略。\n\n此处必填/选填仅为客户填报说明，不新增接收存在性校验；未取得数据不得伪造为0。",
                                    "example": {
                                        "unit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#ohm",
                                        "value": 0.005
                                    }
                                },
                                "numberOfChargingCycles": {
                                    "type": "array",
                                    "items": {"type": "integer", "minimum": 0},
                                    "description": "充电循环次数；整数数组 / 次。\n\nEVB：必填（使用后）；电池开始使用后；之前选填。\n\nLMT：必填（使用后）；电池开始使用后；之前选填。\n\nIND：必填（使用后）；电池开始使用后；之前选填。\n\n此处必填/选填仅为客户填报说明，不新增接收存在性校验；未取得数据不得伪造为0。",
                                    "example": [120]
                                },
                                "numberOfDischargingCycles": {
                                    "type": "array",
                                    "items": {"type": "integer", "minimum": 0},
                                    "description": "放电循环次数；整数数组 / 次。\n\nEVB：必填（使用后）；电池开始使用后；之前选填。\n\nLMT：必填（使用后）；电池开始使用后；之前选填。\n\nIND：必填（使用后）；电池开始使用后；之前选填。\n\n此处必填/选填仅为客户填报说明，不新增接收存在性校验；未取得数据不得伪造为0。",
                                    "example": [119]
                                },
                                "environmentalConditionHistogramSet": {
                                    "type": "object",
                                    "properties": {
                                        "environmentalConditionHistogram": {
                                            "type": "array",
                                            "minItems": 1,
                                            "items": {
                                                "allOf": [{
                                                    "type": "object",
                                                    "properties": {
                                                        "binRangeUnit": {
                                                            "type": "string",
                                                            "minLength": 1,
                                                            "pattern": "^https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#[a-zA-Z0-9_-]+$"
                                                        },
                                                        "binValueUnit": {
                                                            "type": "string",
                                                            "minLength": 1,
                                                            "pattern": "^https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#[a-zA-Z0-9_-]+$"
                                                        },
                                                        "bin": {
                                                            "type": "array",
                                                            "minItems": 1,
                                                            "items": {
                                                                "type": "object",
                                                                "properties": {
                                                                    "lowerBound": {"type": "number"},
                                                                    "upperBound": {"type": "number"},
                                                                    "binValue": {"type": "number", "minimum": 0}
                                                                },
                                                                "required": ["lowerBound", "upperBound", "binValue"]
                                                            }
                                                        }
                                                    },
                                                    "required": ["binRangeUnit", "binValueUnit", "bin"]
                                                }, {
                                                    "properties": {
                                                        "observedCharacteristic": {
                                                            "type": "string",
                                                            "minLength": 1,
                                                            "pattern": "^https://repository.product-passport.ec.europa.eu/core/vocabs/observed-characteristic#[a-zA-Z]+$"
                                                        }
                                                    }, "required": ["observedCharacteristic"], "type": "object"
                                                }], "unevaluatedProperties": false
                                            },
                                            "additionalProperties": false
                                        }
                                    },
                                    "required": ["environmentalConditionHistogram"],
                                    "description": "环境条件及温度分布；直方图集合 / 温度 °C；时长 h。\n\nEVB：必填（使用后）；电池开始使用后；之前选填。\n\nLMT：必填（使用后）；电池开始使用后；之前选填。\n\nIND：必填（使用后）；电池开始使用后；之前选填。\n\n此处必填/选填仅为客户填报说明，不新增接收存在性校验；未取得数据不得伪造为0。",
                                    "example": {
                                        "environmentalConditionHistogram": [{
                                            "binRangeUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#degreeCelsius",
                                            "binValueUnit": "https://repository.product-passport.ec.europa.eu/core/vocabs/measurement-unit#hour",
                                            "bin": [{
                                                "lowerBound": -10,
                                                "upperBound": 25,
                                                "binValue": 8
                                            }, {"lowerBound": 25, "upperBound": 60, "binValue": 16}],
                                            "observedCharacteristic": "https://repository.product-passport.ec.europa.eu/core/vocabs/observed-characteristic#temperature"
                                        }]
                                    }
                                },
                                "negativeEvents": {
                                    "type": "object",
                                    "minProperties": 1,
                                    "propertyNames": {"pattern": "^[A-Za-z]{2}-[A-Za-z]{2}$"},
                                    "description": "事故信息；多语言对象 / 文本。\n\nEVB：必填（使用后）；电池开始使用后；之前选填。\n\nLMT：必填（使用后）；电池开始使用后；之前选填。\n\nIND：必填（使用后）；电池开始使用后；之前选填。\n\n此处必填/选填仅为客户填报说明，不新增接收存在性校验；未取得数据不得伪造为0。",
                                    "properties": {},
                                    "example": {"en-GB": "No accidents recorded", "zh-CN": "无事故记录"}
                                }
                            },
                            "additionalProperties": false,
                            "required": ["systemSn"],
                            "title": "单个电池SN的BMS动态数据",
                            "description": "一条记录对应一个电池SN。分类必填是客户数据准备要求，不使用required强制这些指标存在；已提供的对象须满足子字段结构。"
                        },
                        "BmsSyncRequest": {
                            "type": "object", "properties": {
                                "bcInfo": {
                                    "type": "object",
                                    "additionalProperties": false,
                                    "properties": {
                                        "bustyp": {
                                            "type": "string",
                                            "description": "固定 STANDARD_SYNC",
                                            "minLength": 1,
                                            "pattern": "\\S",
                                            "enum": ["STANDARD_SYNC"]
                                        },
                                        "ifid": {
                                            "type": "string",
                                            "description": "固定 DPP_STANDARD_008",
                                            "minLength": 1,
                                            "pattern": "\\S",
                                            "enum": ["DPP_STANDARD_008"]
                                        },
                                        "ifname": {
                                            "type": "string",
                                            "description": "接口名称，如 BMS动态数据同步",
                                            "minLength": 1,
                                            "pattern": "\\S"
                                        },
                                        "msgid": {
                                            "type": "string",
                                            "description": "发送方内消息编号；原样重试保持不变，内容改变必须换新编号。",
                                            "minLength": 1,
                                            "pattern": "\\S"
                                        },
                                        "sender": {
                                            "type": "string",
                                            "description": "DPP 分配且当前客户端获授权的发送方标识。",
                                            "minLength": 1,
                                            "pattern": "\\S"
                                        },
                                        "receiver": {
                                            "type": "string",
                                            "description": "固定 DPP",
                                            "minLength": 1,
                                            "pattern": "\\S",
                                            "enum": ["DPP"]
                                        },
                                        "sendDt": {
                                            "type": "string",
                                            "description": "yyyy-MM-dd HH:mm:ss；必须为有效日期，时区由双方确认，不是 ISO 8601。",
                                            "minLength": 1,
                                            "pattern": "^\\d{4}-\\d{2}-\\d{2} \\d{2}:\\d{2}:\\d{2}$"
                                        },
                                        "uuid": {
                                            "type": "string",
                                            "description": "标准 UUID 文本，原样重试保持不变。",
                                            "minLength": 1,
                                            "pattern": "\\S",
                                            "format": "uuid"
                                        },
                                        "resendId": {
                                            "type": "string",
                                            "description": "可选扩展字符串；不替代 msgid 的幂等语义。",
                                            "nullable": true
                                        },
                                        "text1": {
                                            "type": "string",
                                            "description": "可选扩展字符串；不替代 msgid 的幂等语义。",
                                            "nullable": true
                                        },
                                        "text2": {
                                            "type": "string",
                                            "description": "可选扩展字符串；不替代 msgid 的幂等语义。",
                                            "nullable": true
                                        },
                                        "text3": {
                                            "type": "string",
                                            "description": "可选扩展字符串；不替代 msgid 的幂等语义。",
                                            "nullable": true
                                        },
                                        "text4": {
                                            "type": "string",
                                            "description": "可选扩展字符串；不替代 msgid 的幂等语义。",
                                            "nullable": true
                                        },
                                        "text5": {
                                            "type": "string",
                                            "description": "可选扩展字符串；不替代 msgid 的幂等语义。",
                                            "nullable": true
                                        }
                                    },
                                    "required": ["bustyp", "ifid", "ifname", "msgid", "sender", "receiver", "sendDt", "uuid"]
                                },
                                "itData": {
                                    "type": "array",
                                    "minItems": 1,
                                    "maxItems": 500,
                                    "items": {"$ref": "#/components/schemas/BmsRecord"}
                                }
                            }, "additionalProperties": false, "required": ["bcInfo", "itData"]
                        }
                    },
                    "responses": {},
                    "securitySchemes": {
                        "TokenHeader1": {
                            "type": "apiKey",
                            "in": "header",
                            "name": "token",
                            "description": "使用标准登录响应body.token，不加Bearer；沿用DPP_STANDARD_008权限。"
                        }
                    }
                }, "servers": [], "security": []
            },
            dom_id: '#swagger-ui',
            deepLinking: true,
            presets: [
                SwaggerUIBundle.presets.apis,
                SwaggerUIStandalonePreset
            ],
            plugins: [
                SwaggerUIBundle.plugins.DownloadUrl
            ],
            layout: "StandaloneLayout", showCommonExtensions: true
        })
        // End Swagger UI call region

        window.ui = ui
    }
