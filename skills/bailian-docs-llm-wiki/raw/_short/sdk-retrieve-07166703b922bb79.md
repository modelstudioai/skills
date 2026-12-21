---
source_url: https://help.aliyun.com/zh/model-studio/rag/sdk-retrieve
---

# 检索知识库中的文档

用阿里云 OpenAPI SDK 检索知识库中的文档。

用 [OpenAPI Retrieve](api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md) 检索单个文档搜索类知识库。只需知识库 ID 和查询语句，无需发布服务。只有百炼 API Key 时，使用 [DashScope 单库检索](../application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md#fa1aa9ede9zck)。

| 目标 | 凭据 | 需要的 ID |
| --- | --- | --- |
| [检索单个库](#example-retrieve) | AccessKey | 知识库 ID |
| [跨库检索](#fa1aa9ede9zck) | 百炼 API Key | 已发布的检索服务 ID |
| [从检索结果提取 JSON](#h2-structured-output) | AccessKey 用于检索，百炼 API Key 用于调用模型 | 知识库 ID |

需要限制检索范围时，参见[按标签和切片标记过滤](#sdk-filters)。

<a id="完整示例"></a>

<a id="example-retrieve"></a>

## 完整示例

运行前，先[安装 SDK 并配置 AccessKey 和业务空间](rag-knowledge-base-openapi-sdk-9fd2b17f7fd77878.md#71fcfbd434agq)。

从[知识库列表](sdk-manage-8237ccc05031a4cb.md#33ab40c8b7zdy)取得 ID。用文档中的产品名称作查询词，检查返回的切片是否包含相应说明。需要模型提取字段时，参见[结构化输出](#h2-structured-output)。

<a id="fig-code-group"></a>

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
# 示例代码仅供参考，请勿在生产环境中直接使用
import os

from alibabacloud_bailian20231229 import models as bailian_20231229_models
from alibabacloud_bailian20231229.client import Client as bailian20231229Client
from alibabacloud_tea_openapi import models as open_api_models
from alibabacloud_tea_util import models as util_models
from alibabacloud_tea_util.client import Client as UtilClient

def check_environment_variables():
    """检查并提示设置必要的环境变量"""
    required_vars = {
        'ALIBABA_CLOUD_ACCESS_KEY_ID': '阿里云访问密钥ID',
        'ALIBABA_CLOUD_ACCESS_KEY_SECRET': '阿里云访问密钥密码',
        'WORKSPACE_ID': '阿里云百炼业务空间ID'
    }
    missing_vars = []
    for var, description in required_vars.items():
        if not os.environ.get(var):
            missing_vars.append(var)
            print(f"错误：请设置 {var} 环境变量 ({description})")

    return len(missing_vars) == 0

# 创建客户端（Client）
def create_client() -> bailian20231229Client:
    """
    创建并配置客户端（Client）。

    返回:
        bailian20231229Client: 配置好的客户端（Client）。
    """
    config = open_api_models.Config(
        access_key_id=os.environ.get('ALIBABA_CLOUD_ACCESS_KEY_ID'),
        access_key_secret=os.environ.get('ALIBABA_CLOUD_ACCESS_KEY_SECRET')
    )
        # 下方接入地址以公有云的公网接入地址为例，可按需更换接入地址。
    config.endpoint = 'bailian.cn-beijing.aliyuncs.com'
    return bailian20231229Client(config)

# 检索知识库
def retrieve_index(client, workspace_id, index_id, query):
    """
    在指定的知识库中检索信息。

    参数:
        client (bailian20231229Client): 客户端（Client）。
        workspace_id (str): 业务空间ID。
        index_id (str): 知识库ID。
        query (str): 检索query。

    返回:
        阿里云百炼服务的响应。
    """
    headers = {}
    retrieve_request = bailian_20231229_models.RetrieveRequest(
        index_id=index_id,
        query=query
    )
    runtime = util_models.RuntimeOptions()
    return client.retrieve_with_options(workspace_id, retrieve_request, headers, runtime)

def main():
    """
    使用阿里云百炼服务检索知识库。

    返回:
        str or None: 如果成功，返回检索召回的文本切片；否则返回 None。
    """
    if not check_environment_variables():
        print("环境变量校验未通过。")
        return
    try:
        print("步骤1：创建Client")
        client = create_client()
        print("步骤2：检索知识库")
        index_id = input("请输入知识库ID：")  # 即 CreateIndex 接口返回的 Data.Id，您也可以在阿里云百炼控制台的知识库页面获取。
        query = input("请输入检索query：")
        workspace_id = os.environ.get('WORKSPACE_ID')
        resp = retrieve_index(client, workspace_id, index_id, query)
        result = UtilClient.to_jsonstring(resp.body)
        print(result)
    except Exception as e:
        print(f"发生错误：{e}")
        return None

if __name__ == '__main__':
    main()
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
// 示例代码仅供参考，请勿在生产环境中直接使用
import com.aliyun.bailian20231229.models.RetrieveRequest;
import com.aliyun.bailian20231229.models.RetrieveResponse;
import com.aliyun.teautil.models.RuntimeOptions;
import com.fasterxml.jackson.databind.ObjectMapper;

import java.util.*;

public class KnowledgeBaseRetrieve {

    /**
     * 检查并提示设置必要的环境变量。
     *
     * @return true 如果所有必需的环境变量都已设置，否则 false
     */
    public static boolean checkEnvironmentVariables() {
        Map<String, String> requiredVars = new HashMap<>();
        requiredVars.put("ALIBABA_CLOUD_ACCESS_KEY_ID", "阿里云访问密钥ID");
        requiredVars.put("ALIBABA_CLOUD_ACCESS_KEY_SECRET", "阿里云访问密钥密码");
        requiredVars.put("WORKSPACE_ID", "阿里云百炼业务空间ID");

        List<String> missingVars = new ArrayList<>();
        for (Map.Entry<String, String> entry : requiredVars.entrySet()) {
            String value = System.getenv(entry.getKey());
            if (value == null || value.isEmpty()) {
                missingVars.add(entry.getKey());
                System.out.println("错误：请设置 " + entry.getKey() + " 环境变量 (" + entry.getValue() + ")");
            }
        }

        return missingVars.isEmpty();
    }

    /**
     * 初始化客户端（Client）。
     *
     * @return 配置好的客户端对象
     */
    public static com.aliyun.bailian20231229.Client createClient() throws Exception {
        com.aliyun.teaopenapi.models.Config config = new com.aliyun.teaopenapi.models.Config()
                .setAccessKeyId(System.getenv("ALIBABA_CLOUD_ACCESS_KEY_ID"))
                .setAccessKeySecret(System.getenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET"));
        // 下方接入地址以公有云的公网接入地址为例，可按需更换接入地址。
        config.endpoint = "bailian.cn-beijing.aliyuncs.com";
        return new com.aliyun.bailian20231229.Client(config);
    }

    /**
     * 在指定的知识库中检索信息。
     *
     * @param client         客户端对象（bailian20231229Client）
     * @param workspaceId    业务空间ID
     * @param indexId        知识库ID
     * @param query          检索查询语句
     * @return               阿里云百炼服务的响应
     */
    public static RetrieveResponse retrieveIndex(com.aliyun.bailian20231229.Client client, String workspaceId, String indexId, String query) throws Exception {
        RetrieveRequest retrieveRequest = new RetrieveRequest();
        retrieveRequest.setIndexId(indexId);
        retrieveRequest.setQuery(query);
        RuntimeOptions runtime = new RuntimeOptions();
        return client.retrieveWithOptions(workspaceId, retrieveRequest, null, runtime);
    }

    /**
     * 使用阿里云百炼服务检索知识库。
     */
    public static void main(String[] args) {
        if (!checkEnvironmentVariables()) {
            System.out.println("环境变量校验未通过。");
            return;
        }

        try {
            // 步骤1：初始化客户端（Client）
            System.out.println("步骤1：创建Client");
            com.aliyun.bailian20231229.Client client = createClient();

            // 步骤2：检索知识库
            System.out.println("步骤2：检索知识库");
            Scanner scanner = new Scanner(System.in);
            System.out.print("请输入知识库ID："); // 即 CreateIndex 接口返回的 Data.Id，您也可以在阿里云百炼控制台的知识库页面获取。
            String indexId = scanner.nextLine();
            System.out.print("请输入检索query：");
            String query = scanner.nextLine();
            String workspaceId = System.getenv("WORKSPACE_ID");
            RetrieveResponse resp = retrieveIndex(client, workspaceId, indexId, query);

            // 请自行安装jackson-databind。将响应体responsebody转换为 JSON 字符串
            ObjectMapper mapper = new ObjectMapper();
            String result = mapper.writeValueAsString(resp.getBody());
            System.out.println(result);
        } catch (Exception e) {
            System.out.println("发生错误：" + e.getMessage());
        }
    }
}
```

<a id="fig-code-group-php-tab"></a>

PHP

<a id="code-code-group-php"></a>

```php
<?php
// 示例代码仅供参考，请勿在生产环境中直接使用
namespace AlibabaCloud\SDK\Sample;

use AlibabaCloud\Dara\Models\RuntimeOptions;
use AlibabaCloud\SDK\Bailian\V20231229\Bailian;
use \Exception;

use Darabonba\OpenApi\Models\Config;
use AlibabaCloud\SDK\Bailian\V20231229\Models\RetrieveRequest;

class KnowledgeBaseRetrieve {

    /**
    * 检查并提示设置必要的环境变量。
    *
    * @return bool 返回 true 如果所有必需的环境变量都已设置，否则 false。
    */
    public static function checkEnvironmentVariables() {
        $requiredVars = [
            'ALIBABA_CLOUD_ACCESS_KEY_ID' => '阿里云访问密钥ID',
            'ALIBABA_CLOUD_ACCESS_KEY_SECRET' => '阿里云访问密钥密码',
            'WORKSPACE_ID' => '阿里云百炼业务空间ID'
        ];
        $missingVars = [];
        foreach ($requiredVars as $var => $description) {
            if (!getenv($var)) {
                $missingVars[] = $var;
                echo "错误：请设置 $var 环境变量 ($description)\n";
            }
        }
        return count($missingVars) === 0;
    }

    /**
     * 初始化客户端（Client）。
     *
     * @return Bailian 配置好的客户端对象（Client）。
     */
    public static function createClient(){
        $config = new Config([
            "accessKeyId" => getenv("ALIBABA_CLOUD_ACCESS_KEY_ID"),
            "accessKeySecret" => getenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET")
        ]);
        // 下方接入地址以公有云的公网接入地址为例，可按需更换接入地址。
        $config->endpoint = 'bailian.cn-beijing.aliyuncs.com';
        return new Bailian($config);
    }

     /**
     * 在指定的知识库中检索信息。
     *
     * @param Bailian $client 客户端对象（Client）。
     * @param string $workspaceId 业务空间ID
     * @param string $indexId 知识库ID
     * @param string $query 检索查询语句
     * @return RetrieveResponse 阿里云百炼服务的响应
     * @throws Exception
     */
    public static function retrieveIndex($client, $workspaceId, $indexId, $query) {
        $headers = [];
        $retrieveRequest = new RetrieveRequest([
            "query" => $query,
            "indexId" => $indexId
        ]);
        $runtime = new RuntimeOptions([]);
        return $client->retrieveWithOptions($workspaceId, $retrieveRequest, $headers, $runtime);
    }

    /**
     * 使用阿里云百炼服务检索知识库。
     */
    public static function main($args){
        if (!self::checkEnvironmentVariables()) {
            echo "环境变量校验未通过。\n";
            return;
        }

        try {
            // 步骤1：创建Client
            echo "步骤1：创建Client\n";
            $client = self::createClient();

            // 步骤2：检索知识库
            echo "步骤2：检索知识库\n";
            $indexId = readline("请输入知识库ID："); // 即 CreateIndex 接口返回的 Data.Id，您也可以在阿里云百炼控制台的知识库页面获取。
            $query = readline("请输入检索query：");
            $workspaceId = getenv("WORKSPACE_ID");
            // 调用检索方法
            $resp = self::retrieveIndex($client, $workspaceId, $indexId, $query);
            // 将响应体responsebody转换为 JSON 字符串
            $result = json_encode($resp->body, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);
            echo $result . "\n";
        } catch (Exception $e) {
            echo "发生错误：" . $e->getMessage() . "\n";
        }
    }
}
$path = __DIR__ . '/vendor/autoload.php';
if (file_exists($path)) {
    require_once $path;
}
KnowledgeBaseRetrieve::main(array_slice($argv, 1));
```

<a id="fig-code-group-node-js-tab"></a>

Node.js

<a id="code-code-group-node-js"></a>

```javascript
// 示例代码仅供参考，请勿在生产环境中直接使用
'use strict';

const bailian20231229 = require('@alicloud/bailian20231229');
const OpenApi = require('@alicloud/openapi-client');
const Util = require('@alicloud/tea-util');
const Tea = require('@alicloud/tea-typescript');

class KbRetrieve {

    /**
     * 检查并提示设置必要的环境变量
     * @returns {boolean} - 如果所有必需的环境变量都已设置，返回 true；否则返回 false
     */
    static checkEnvironmentVariables() {
        const requiredVars = {
            'ALIBABA_CLOUD_ACCESS_KEY_ID': '阿里云访问密钥ID',
            'ALIBABA_CLOUD_ACCESS_KEY_SECRET': '阿里云访问密钥密码',
            'WORKSPACE_ID': '阿里云百炼业务空间ID'
        };

        const missing = [];
        for (const [varName, desc] of Object.entries(requiredVars)) {
            if (!process.env[varName]) {
                console.error(`错误：请设置 ${varName} 环境变量 (${desc})`);
                missing.push(varName);
            }
        }
        return missing.length === 0;
    }

    /**
     * 创建并配置客户端（Client）
     * @return Client
     * @throws Exception
     */
    static createClient() {
        const config = new OpenApi.Config({
            accessKeyId: process.env.ALIBABA_CLOUD_ACCESS_KEY_ID,
            accessKeySecret: process.env.ALIBABA_CLOUD_ACCESS_KEY_SECRET
        });
        // 下方接入地址以公有云的公网接入地址为例，可按需更换接入地址
        config.endpoint = 'bailian.cn-beijing.aliyuncs.com';
        return new bailian20231229.default(config);
    }

    /**
     * 在指定的知识库中检索信息
     * @param {import('@alicloud/bailian20231229').default} client 客户端（Client）
     * @param {string} workspaceId 业务空间ID
     * @param {string} indexId 知识库ID
     * @param {string} query 检索query
     * @returns {Promise<bailian20231229.RetrieveResponse>} 阿里云百炼服务的响应
     */
    static async retrieveIndex(client, workspaceId, indexId, query) {
        /** @type {Record<string,string>} */ const headers = {};
        const req = new bailian20231229.RetrieveRequest({
            indexId,
            query
        });
        const runtime = new Util.RuntimeOptions({});
        return await client.retrieveWithOptions(workspaceId, req, headers, runtime);
    }

    /**
     * 使用阿里云百炼服务检索知识库
     */
    static async main(args) {
        if (!this.checkEnvironmentVariables()) {
            console.log("环境变量校验未通过。");
            return;
        }

        const readline = require('readline').createInterface({
            input: process.stdin,
            output: process.stdout
        });

        try {
            console.log("步骤1：创建Client")
            const client = this.createClient();

            console.log("步骤2：检索知识库")
            const indexId = await new Promise((resolve, reject) => {
                // 知识库ID即 CreateIndex 接口返回的 Data.Id，您也可以在阿里云百炼控制台的知识库页面获取
                readline.question("请输入知识库ID：", (ans) => {
                    ans.trim() ? resolve(ans) : reject(new Error("知识库ID不能为空"));
                });
            });
            const query = await new Promise((resolve, reject) => {
                readline.question("请输入检索query：", (ans) => {
                    ans.trim() ? resolve(ans) : reject(new Error("检索query不能为空"));
                });
            });
            const workspaceId = process.env.WORKSPACE_ID;
            const resp = await this.retrieveIndex(client, workspaceId, indexId, query);
            const result = JSON.stringify(resp.body);
            console.log(result);
        } catch (err) {
            console.error(`发生错误：${err.message}`);
            return;
        } finally {
            readline.close();
        }
    }
}

exports.KbRetrieve = KbRetrieve;
KbRetrieve.main(process.argv.slice(2));
```

<a id="fig-code-group-c-tab"></a>

C#

<a id="code-code-group-c"></a>

```csharp
// 示例代码仅供参考，请勿在生产环境中直接使用
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Text;

using Newtonsoft.Json;
using Tea;
using Tea.Utils;

namespace AlibabaCloud.SDK.KnowledgeBase
{
    public class KnowledgeBaseRetrieve
    {
        /// <summary>
        /// 检查并提示设置必要的环境变量。
        /// </summary>
        /// <returns>如果所有必需的环境变量都已设置，返回 true；否则返回 false。</returns>
        public static bool CheckEnvironmentVariables()
        {
            var requiredVars = new Dictionary<string, string>
            {
                { "ALIBABA_CLOUD_ACCESS_KEY_ID", "阿里云访问密钥ID" },
                { "ALIBABA_CLOUD_ACCESS_KEY_SECRET", "阿里云访问密钥密码" },
                { "WORKSPACE_ID", "阿里云百炼业务空间ID" }
            };

            var missingVars = new List<string>();
            foreach (var entry in requiredVars)
            {
                string value = Environment.GetEnvironmentVariable(entry.Key);
                if (string.IsNullOrEmpty(value))
                {
                    missingVars.Add(entry.Key);
                    Console.WriteLine($"错误：请设置 {entry.Key} 环境变量（{entry.Value}）");
                }
            }

            return missingVars.Count == 0;
        }

        /// <summary>
        /// 初始化客户端（Client）。
        /// </summary>
        /// <returns>配置好的客户端对象</returns>
        /// <exception cref="Exception">初始化过程中发生错误时抛出异常</exception>
        public static AlibabaCloud.SDK.Bailian20231229.Client CreateClient()
        {
            var config = new AlibabaCloud.OpenApiClient.Models.Config
            {
                AccessKeyId = Environment.GetEnvironmentVariable("ALIBABA_CLOUD_ACCESS_KEY_ID"),
                AccessKeySecret = Environment.GetEnvironmentVariable("ALIBABA_CLOUD_ACCESS_KEY_SECRET"),
            };
            // 下方接入地址以公有云的公网接入地址为例，可按需更换接入地址。
            config.Endpoint = "bailian.cn-beijing.aliyuncs.com";
            return new AlibabaCloud.SDK.Bailian20231229.Client(config);
        }

        /// <summary>
        /// 在指定的知识库中检索信息。
        /// </summary>
        /// <param name="client">客户端对象（bailian20231229Client）</param>
        /// <param name="workspaceId">业务空间ID</param>
        /// <param name="indexId">知识库ID</param>
        /// <param name="query">检索查询语句</param>
        /// <returns>阿里云百炼服务的响应</returns>
        /// <exception cref="Exception">如果调用失败</exception>
        public static AlibabaCloud.SDK.Bailian20231229.Models.RetrieveResponse RetrieveIndex(
            AlibabaCloud.SDK.Bailian20231229.Client client,
            string workspaceId,
            string indexId,
            string query)
        {
            var headers = new Dictionary<string, string>() { };
            var retrieveRequest = new AlibabaCloud.SDK.Bailian20231229.Models.RetrieveRequest
            {
                IndexId = indexId,
                Query = query
            };
            var runtime = new AlibabaCloud.TeaUtil.Models.RuntimeOptions();
            return client.RetrieveWithOptions(workspaceId, retrieveRequest, headers, runtime);
        }

        /// <summary>
        /// 使用阿里云百炼服务检索知识库。
        /// </summary>
        public static void Main(string[] args)
        {
            if (!CheckEnvironmentVariables())
            {
                Console.WriteLine("环境变量校验未通过。");
                return;
            }

            try
            {
                // 步骤1：初始化客户端（Client）
                Console.WriteLine("步骤1：创建Client");
                Bailian20231229.Client client = CreateClient();

                // 步骤2：检索知识库
                Console.WriteLine("步骤2：检索知识库");
                Console.Write("请输入知识库ID："); // 即 CreateIndex 接口返回的 Data.Id，您也可以在阿里云百炼控制台的知识库页面获取。
                string indexId = Console.ReadLine();
                Console.Write("请输入检索query：");
                string query = Console.ReadLine();
                string workspaceId = Environment.GetEnvironmentVariable("WORKSPACE_ID");
                Bailian20231229.Models.RetrieveResponse resp = RetrieveIndex(client, workspaceId, indexId, query);

                // 请自行安装Newtonsoft.Json。将响应体responsebody转换为 JSON 字符串
                var mapper = new JsonSerializerSettings { Formatting = Formatting.Indented };
                string result = JsonConvert.SerializeObject(resp.Body, mapper);
                Console.WriteLine(result);
            }
            catch (Exception e)
            {
                Console.WriteLine("发生错误：" + e.Message);
            }
        }
    }
}
```

<a id="fig-code-group-go-tab"></a>

Go

<a id="code-code-group-go"></a>

```go
// 示例代码仅供参考，请勿在生产环境中直接使用
package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"

	bailian20231229 "github.com/alibabacloud-go/bailian-20231229/v2/client"
	openapi "github.com/alibabacloud-go/darabonba-openapi/v2/client"
	util "github.com/alibabacloud-go/tea-utils/v2/service"
	"github.com/alibabacloud-go/tea/tea"
)

// checkEnvironmentVariables 检查并提示设置必要的环境变量。
func checkEnvironmentVariables() bool {
	// 必要的环境变量及其描述。
	requiredVars := map[string]string{
		"ALIBABA_CLOUD_ACCESS_KEY_ID":     "阿里云访问密钥ID",
		"ALIBABA_CLOUD_ACCESS_KEY_SECRET": "阿里云访问密钥密码",
		"WORKSPACE_ID":                    "阿里云百炼业务空间ID",
	}

	var missingVars []string
	for varName, desc := range requiredVars {
		if os.Getenv(varName) == "" {
			fmt.Printf("错误：请设置 %s 环境变量 (%s)\n", varName, desc)
			missingVars = append(missingVars, varName)
		}
	}

	return len(missingVars) == 0
}

// createClient 创建并配置客户端（Client）。
//
// 返回:
//   - *client.Bailian20231229Client: 配置好的客户端（Client）。
//   - error: 错误信息。
func createClient() (_result *bailian20231229.Client, _err error) {
	config := &openapi.Config{
		AccessKeyId:     tea.String(os.Getenv("ALIBABA_CLOUD_ACCESS_KEY_ID")),
		AccessKeySecret: tea.String(os.Getenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET")),
	}
	// 下方接入地址以公有云的公网接入地址为例，可按需更换接入地址。
	config.Endpoint = tea.String("bailian.cn-beijing.aliyuncs.com")
	_result = &bailian20231229.Client{}
	_result, _err = bailian20231229.NewClient(config)
	return _result, _err
}

// retrieveIndex 在指定的知识库中检索信息。
//
// 参数:
//   - client (bailian20231229.Client): 客户端（Client）。
//   - workspaceId (string): 业务空间ID。
//   - indexId（string）: 知识库ID。
//   - query（string）: 检索查询语句
//
// 返回:
//   - *bailian20231229.RetrieveResponse: 阿里云百炼服务的响应。
//   - error: 错误信息。
func retrieveIndex(client *bailian20231229.Client, workspaceId, indexId, query string) (*bailian20231229.RetrieveResponse, error) {
	headers := make(map[string]*string)
	request := &bailian20231229.RetrieveRequest{
		IndexId: tea.String(indexId),
		Query:   tea.String(query),
	}
	runtime := &util.RuntimeOptions{}
	return client.RetrieveWithOptions(tea.String(workspaceId), request, headers, runtime)
}

// 主函数。
func main() {
	if !checkEnvironmentVariables() {
		fmt.Println("环境变量校验未通过。")
		return
	}

	// 步骤1：初始化客户端（Client）
	fmt.Println("步骤1：创建Client")
	client, err := createClient()
	if err != nil {
		fmt.Println("创建客户端失败:", err)
		return
	}

	// 步骤2：检索知识库
	fmt.Println("步骤2：检索知识库")
	reader := bufio.NewReader(os.Stdin)
	fmt.Print("请输入知识库ID：") // 即 CreateIndex 接口返回的 Data.Id，您也可以在阿里云百炼控制台的知识库页面获取。
	indexId, _ := reader.ReadString('\n')
	indexId = strings.TrimSpace(indexId)
	fmt.Print("请输入检索query：")
	query, _ := reader.ReadString('\n')
	query = strings.TrimSpace(query)
	workspaceId := os.Getenv("WORKSPACE_ID")
	resp, err := retrieveIndex(client, workspaceId, indexId, query)
	if err != nil {
		fmt.Printf("检索失败：%v\n", err)
		return
	}
        fmt.Println(resp.Body)
}
```

[查看分步说明](#fa1aa9ede9zck)

<a id="按标签和切片标记过滤"></a>

<a id="sdk-filters"></a>

## 按标签和切片标记过滤

Python SDK 将 `SearchFilters` 编码为查询参数。给 `RetrieveRequest` 传入 `search_filters` 即可，无需手动拼接 URL 或再次编码。标签数组要用 `json.dumps` 转成字符串。通过 [API Key 直接检索](../application-api-reference/rag-api/knowledge/rag-api-retrieve.md#filters)时，`tags` 在 JSON 请求体中直接使用数组。

下面的代码复用完整示例中的客户端和 ID，只检索标签为 `manual_v2` 且标记为参与检索的切片。先将标签和问题换成文档中的实际值。

<a id="code-block"></a>

```python
import json
from alibabacloud_bailian20231229 import models

request = models.RetrieveRequest(
    index_id=index_id,
    query="星野 A17 的价格是多少？",
    rerank_top_n=2,
    search_filters=[
        {"tags": json.dumps(["manual_v2"])},
        {"is_displayed_chunk_content": "true"},
    ],
)
response = client.retrieve(workspace_id, request)
if not response.body.success:
    raise RuntimeError(response.body.code)
for node in response.body.data.nodes or []:
    print(node.metadata.get("doc_id"), node.text)
```

`is_displayed_chunk_content` 放在 `search_filters` 的条件对象中，值为字符串 `"true"`。省略此条件时，标记为 `false` 的切片仍可能命中。可对比过滤前后的 `doc_id`，再用不存在的标签验证结果为空。

<a id="多库检索和应用问答"></a>

<a id="fa1aa9ede9zck"></a>

## 多库检索和应用问答

要生成回答，在[调用应用](call-single-agent-application-7bb88312c0915edf.md)时通过 `rag_options` 传入 `index_id`。模型会结合问题和召回的切片生成回答。

要跨库检索并返回按相关性排序的切片，使用 [DashScope Search](../application-api-reference/rag-api/knowledge/knowledgesearch.md)。以下代码改用百炼 API Key 和已发布的检索服务 ID。

-   **agent\_id：**知识检索服务（agent）实例 ID。在控制台[知识检索服务页面](https://bailian.console.aliyun.com/cn-beijing/rag/retrieval/list)创建并发布后获取。
    
-   **API Key：**阿里云百炼 API Key。在控制台[API Key 页面](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)获取。
    
-   **workspace\_id：**知识库所在的业务空间，用于拼接 Base URL（`https://{workspaceId}.cn-beijing.maas.aliyuncs.com`）。在控制台[业务空间管理](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)获取。
    
    > 子账号只能检索自己[已加入的业务空间](../model-user-guide/security-and-compliance/permission-management-overview.md#dac6676deelh2)中的知识库。
    

检索策略（多库权重、知识路由、混排模型等）预先在控制台配置进服务实例并发布，调用方只需传入检索意图（`query`/`images`）与`agent_id`，无需在请求中维护检索策略参数。

> **重要**
>
> -   调用前须在百炼控制台[知识检索服务页面](https://bailian.console.aliyun.com/cn-beijing/rag/retrieval/list)创建并发布知识检索服务（agent），获取服务 ID（`agent_id`）。未发布时返回 Agent 未发布错误。
> -   默认按实例绑定的知识库维度限流；绑定多个知识库时取最低并发。标准版知识库表现为每 10 秒最多 10 次请求，旗舰版按 RCU 配置（1 RCU = 50 QPS）。如遇限流，请稍后重试。完整规则见[限流](../application-api-reference/rag-api/rag-api-rate-limits.md)。

下列示例从环境变量 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY` 读取业务空间 ID 和 API Key。将 `aid-xxxxxxxxxxxxxxxx` 替换为已发布的检索服务 ID。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-curl-tab"></a>

cURL

<a id="code-code-group-2-curl"></a>

```bash
curl -X POST "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "aid-xxxxxxxxxxxxxxxx",
    "query": "请介绍一下阿里云百炼手机X1。",
    "images": []
  }'
```

<a id="fig-code-group-2-python-tab"></a>

Python

<a id="code-code-group-2-python"></a>

```python
import os
import requests

resp = requests.post(
    f"https://{os.environ['WORKSPACE_ID']}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search",
    headers={
        "Authorization": f"Bearer {os.getenv('DASHSCOPE_API_KEY')}",
        "Content-Type": "application/json",
    },
    json={
        "agent_id": "aid-xxxxxxxxxxxxxxxx",
        "query": "请介绍一下阿里云百炼手机X1。",
        "images": [],
    },
)
print(resp.json())
```

<a id="accordion-请求示例"></a>

请求示例

<a id="code-block-2"></a>

```json
{
  "agent_id": "aid-xxxxxxxxxxxxxxxx",
  "query": "请介绍一下阿里云百炼手机X1。",
  "images": []
}
```

<a id="accordion-响应示例"></a>

响应示例

<a id="code-block-3"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "status": "SUCCESS",
  "success": true,
  "message": "success",
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "data": {
    "total": 3,
    "nodes": [
      {
        "score": 0.9201,
        "text": "阿里云百炼手机产品介绍阿里云百炼 X1 ——畅享极致视界：搭载 6.7英寸 1440 x 3200像素超清屏幕，搭配 120Hz刷新率，流畅视觉体验跃然眼前。256GB海量存储空间与 12GB RAM强强联合，无论是大型游戏还是多任务处理，都能轻松应对。5000mAh电池长续航，加上超感光四摄系统，记录生活每一刻精彩。参考售价：4599- 4999",
        "metadata": {
          "doc_id": "file_0b21e0a852cd40cd9741c54fefbb61cd_10xxxxxx",
          "doc_name": "阿里云百炼系列手机产品介绍",
          "title": "阿里云百炼手机产品介绍",
          "content": "阿里云百炼手机产品介绍阿里云百炼 X1 ——畅享极致视界：搭载 6.7英寸 1440 x 3200像素超清屏幕，搭配 120Hz刷新率，流畅视觉体验跃然眼前。256GB海量存储空间与 12GB RAM强强联合，无论是大型游戏还是多任务处理，都能轻松应对。5000mAh电池长续航，加上超感光四摄系统，记录生活每一刻精彩。参考售价：4599- 4999",
          "pipeline_id": "mymxbdxxxx",
          "workspace_id": "llm-xxxxxxxxxxxxxxxx",
          "_id": "llm-xxxxxxxxxxxxxxxx_mymxbd6172_file_0b21e0a852cd40cd9741c54fefbb61cd_10xxxxxx_0_0",
          "_knowledge_type": "document",
          "_knowledge_scene": "basic_document_qa"
        }
      }
    ],
    "cost_time": 2629
  }
}
```

<a id="结构化输出"></a>

<a id="h2-structured-output"></a>

## 结构化输出

知识库检索 API 不支持 `response_format` 参数。如需 JSON 格式输出，需在**模型调用层**设置 `response_format`。

以 Python SDK `alibabacloud_bailian20231229` 2.14.3 为例，`RetrieveRequest` 共 15 个字段：`index_id`、`query`、`dense_similarity_top_k`、`enable_reranking`、`enable_rewrite`、`extra`、`images`、`query_history`、`rerank`、`rerank_min_score`、`rerank_top_n`、`rewrite`、`save_retriever_history`、`search_filters`、`sparse_similarity_top_k`，其中不含 `response_format`。

Agent API 的 `instructions` 字段可通过提示词指定 JSON 输出格式，即创建应用时将“请以 JSON 格式输出”写入 `instructions`。

阿里云百炼不直接生成 JSON 文件，返回的 JSON 内容需由调用方自行写入文件。

<a id="知识库检索-json-输出"></a>

<a id="h3-structured-output-example"></a>

### 知识库检索 + JSON 输出

**可选，需两种凭证。** 本示例使用北京地域的文档搜索类知识库。先按[前置步骤](rag-knowledge-base-openapi-sdk-9fd2b17f7fd77878.md#71fcfbd434agq)配置 AccessKey 和 `WORKSPACE_ID`，用于调用 `Retrieve`。再运行 `python -m pip install -U openai`，并将同一业务空间的 [API Key](../model-api-reference/preparations/get-api-key.md) 配置为 `DASHSCOPE_API_KEY`，用于调用模型。将 `YOUR_INDEX_ID` 替换为知识库 ID。模型仅提取本次召回的切片中的信息。

<a id="code-block-4"></a>

```python
import json
import os

from alibabacloud_bailian20231229.client import Client
from alibabacloud_bailian20231229 import models
from alibabacloud_tea_openapi.models import Config
from alibabacloud_tea_util.models import RuntimeOptions
from openai import OpenAI

workspace_id = os.environ["WORKSPACE_ID"]
client = Client(Config(
    access_key_id=os.environ["ALIBABA_CLOUD_ACCESS_KEY_ID"],
    access_key_secret=os.environ["ALIBABA_CLOUD_ACCESS_KEY_SECRET"],
    endpoint="bailian.cn-beijing.aliyuncs.com"
))
request = models.RetrieveRequest(index_id="YOUR_INDEX_ID", query="产品型号和价格")
body = client.retrieve_with_options(workspace_id, request, {}, RuntimeOptions()).body
if not body.success or str(body.status) != "200":
    raise RuntimeError(f"Retrieve failed: {body.code}")
nodes = body.data.nodes if body.data else None
context = "\n".join(n.text for n in (nodes or []) if n.text)
if not context.strip():
    raise ValueError("No matching text chunks")

model_client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url=f"https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)
resp = model_client.chat.completions.create(
    model="qwen-plus",
    messages=[
        {"role": "system", "content": "仅从用户提供的资料中提取产品型号和价格。以 JSON 对象返回结果，缺失的信息用 null 表示。"},
        {"role": "user", "content": context}
    ],
    response_format={"type": "json_object"},
    extra_body={"enable_thinking": False}
)
result = json.loads(resp.choices[0].message.content)
print(json.dumps(result, ensure_ascii=False))
```

更多模型参数，请参见[OpenAI 兼容接口](../model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。
