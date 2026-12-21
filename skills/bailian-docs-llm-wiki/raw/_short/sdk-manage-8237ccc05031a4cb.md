---
source_url: https://help.aliyun.com/zh/model-studio/rag/sdk-manage
---

# 查询和删除知识库

用阿里云 OpenAPI SDK 查询和删除知识库。

要找回知识库 ID，先用 `ListIndices` 查询当前业务空间。获得 ID 后即可[检索文档](sdk-retrieve-07166703b922bb79.md#example-retrieve)或[追加或替换文档](sdk-update-09d63da4265050ed.md#f75fa46eb7r1i)。

要区分文档搜索和图片问答，请[核对建库参数](#check-type)。

<a id="完整示例"></a>

<a id="example-manage"></a>

## 完整示例

运行前，先[安装 SDK 并配置 AccessKey 和业务空间](rag-knowledge-base-openapi-sdk-9fd2b17f7fd77878.md#71fcfbd434agq)。

选择 `1`，程序会逐页列出当前业务空间可见的知识库 ID 和名称。**选择 `2` 会进入永久删除流程。** 请仅使用测试库，先在控制台解除应用关联，再核对 ID 并确认删除。

删除知识库后，源文件仍在数据集中。要清理测试文件，请先[检查跨库引用](#source-file)。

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

# 查看知识库
def list_indices(client, workspace_id, page_number=1):
    """
    获取指定业务空间下一个或多个知识库的详细信息。

    参数:
        client (bailian20231229Client): 客户端（Client）。
        workspace_id (str): 业务空间ID。

    返回:
        阿里云百炼服务的响应。
    """
    headers = {}
    list_indices_request = bailian_20231229_models.ListIndicesRequest(page_number=str(page_number), page_size="10")
    runtime = util_models.RuntimeOptions()
    return client.list_indices_with_options(workspace_id, list_indices_request, headers, runtime)

# 删除知识库
def delete_index(client, workspace_id, index_id):
    """
    永久性删除指定的知识库。

    参数:
        client (bailian20231229Client): 客户端（Client）。
        workspace_id (str): 业务空间ID。
        index_id (str): 知识库ID。

    返回:
        阿里云百炼服务的响应。
    """
    headers = {}
    delete_index_request = bailian_20231229_models.DeleteIndexRequest(
        index_id=index_id
    )
    runtime = util_models.RuntimeOptions()
    return client.delete_index_with_options(workspace_id, delete_index_request, headers, runtime)

def main():
    if not check_environment_variables():
        print("环境变量校验未通过。")
        return
    try:
        start_option = input(
            "请选择要执行的操作：\n1. 查看知识库\n2. 删除知识库\n请输入选项（1或2）：")
        if start_option == '1':
            # 查看知识库
            print("\n执行查看知识库")
            workspace_id = os.environ.get('WORKSPACE_ID')
            client = create_client()
            page = 1
            while True:
                body = list_indices(client, workspace_id, page).body
                data = body.data
                if not body.success or not data or data.page_number != page or not data.page_size or data.total_count is None:
                    raise RuntimeError("ListIndices failed or returned an unexpected page")
                if data.total_count and not data.indices:
                    raise RuntimeError("Empty page. Check for changes and retry.")
                for row in data.indices or []:
                    print(f"{row.id}  {row.name}")
                print(f"Page {page}, total {data.total_count}")
                if page * data.page_size >= data.total_count:
                    break
                page += 1
        elif start_option == '2':
            print("\n执行删除知识库")
            workspace_id = os.environ.get('WORKSPACE_ID')
            index_id = input("请输入知识库ID：")  # 即 CreateIndex 接口返回的 Data.Id，您也可以在阿里云百炼控制台的知识库页面获取。
            # 删除前二次确认
            while True:
                confirm = input(f"您确定要永久性删除该知识库 {index_id} 吗？(y/n): ").strip().lower()
                if confirm == 'y':
                    break
                elif confirm == 'n':
                    print("已取消删除操作。")
                    return
                else:
                    print("无效输入，请输入 y 或 n。")
            client = create_client()
            resp = delete_index(client, workspace_id, index_id)
            if str(resp.body.status) == '200':
                print(f"知识库{index_id}删除成功！")
            else:
                err_info = UtilClient.to_jsonstring(resp.body)
                print(f"发生错误：{err_info}")
        else:
            print("无效的选项，程序退出。")
            return
    except Exception as e:
        print(f"发生错误：{e}")
        return

if __name__ == '__main__':
    main()
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
// 示例代码仅供参考，请勿在生产环境中直接使用
import com.aliyun.bailian20231229.models.DeleteIndexResponse;
import com.aliyun.bailian20231229.models.ListIndicesResponse;
import com.fasterxml.jackson.databind.ObjectMapper;

import java.util.*;

public class KnowledgeBaseManage {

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
     * 创建并配置客户端（Client）
     *
     * @return 配置好的客户端（Client）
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
     * 获取指定业务空间下一个或多个知识库的详细信息
     *
     * @param client      客户端（Client）
     * @param workspaceId 业务空间ID
     * @return 阿里云百炼服务的响应
     */
    public static ListIndicesResponse listIndices(com.aliyun.bailian20231229.Client client, String workspaceId, int page) throws Exception {
        Map<String, String> headers = new HashMap<>();
        com.aliyun.bailian20231229.models.ListIndicesRequest listIndicesRequest = new com.aliyun.bailian20231229.models.ListIndicesRequest()
                .setPageNumber(String.valueOf(page)).setPageSize("10");
        com.aliyun.teautil.models.RuntimeOptions runtime = new com.aliyun.teautil.models.RuntimeOptions();
        return client.listIndicesWithOptions(workspaceId, listIndicesRequest, headers, runtime);
    }

    /**
     * 永久性删除指定的知识库
     *
     * @param client      客户端（Client）
     * @param workspaceId 业务空间ID
     * @param indexId     知识库ID
     * @return 阿里云百炼服务的响应
     */
    public static DeleteIndexResponse deleteIndex(com.aliyun.bailian20231229.Client client, String workspaceId, String indexId) throws Exception {
        Map<String, String> headers = new HashMap<>();
        com.aliyun.bailian20231229.models.DeleteIndexRequest deleteIndexRequest = new com.aliyun.bailian20231229.models.DeleteIndexRequest();
        deleteIndexRequest.setIndexId(indexId);
        com.aliyun.teautil.models.RuntimeOptions runtime = new com.aliyun.teautil.models.RuntimeOptions();
        return client.deleteIndexWithOptions(workspaceId, deleteIndexRequest, headers, runtime);
    }

    /**
     * 主函数
     */
    public static void main(String[] args) {
        if (!checkEnvironmentVariables()) {
            System.out.println("环境变量校验未通过。");
            return;
        }

        try {
            Scanner scanner = new Scanner(System.in);
            System.out.print("请选择要执行的操作：\n1. 查看知识库\n2. 删除知识库\n请输入选项（1或2）：");
            String startOption = scanner.nextLine();
            com.aliyun.bailian20231229.Client client = createClient();
            if (startOption.equals("1")) {
                // 查看知识库
                System.out.println("\n执行查看知识库");
                String workspaceId = System.getenv("WORKSPACE_ID");
                for (int page = 1; ; page++) {
                    ListIndicesResponse response = listIndices(client, workspaceId, page);
                    com.aliyun.bailian20231229.models.ListIndicesResponseBody.ListIndicesResponseBodyData data = response.getBody().getData();
                    if (!Boolean.TRUE.equals(response.getBody().getSuccess()) || data == null
                            || data.getPageNumber() != page || data.getTotalCount() == null || data.getPageSize() <= 0)
                        throw new IllegalStateException("ListIndices failed or returned an unexpected page");
                    if (data.getTotalCount() > 0 && (data.getIndices() == null || data.getIndices().isEmpty()))
                        throw new IllegalStateException("Empty page. Check for changes and retry.");
                    if (data.getIndices() != null)
                        data.getIndices().forEach(row -> System.out.println(row.getId() + "  " + row.getName()));
                    System.out.printf("Page %d, total %d%n", page, data.getTotalCount());
                    if ((long) page * data.getPageSize() >= data.getTotalCount()) break;
                }
            } else if (startOption.equals("2")) {
                System.out.println("\n执行删除知识库");
                String workspaceId = System.getenv("WORKSPACE_ID");
                System.out.print("请输入知识库ID："); // 即 CreateIndex 接口返回的 Data.Id，您也可以在阿里云百炼控制台的知识库页面获取。
                String indexId = scanner.nextLine();
                // 删除前二次确认
                boolean confirm = false;
                while (!confirm) {
                    System.out.print("您确定要永久性删除该知识库 " + indexId + " 吗？(y/n): ");
                    String input = scanner.nextLine().trim().toLowerCase();
                    if (input.equals("y")) {
                        confirm = true;
                    } else if (input.equals("n")) {
                        System.out.println("已取消删除操作。");
                        return;
                    } else {
                        System.out.println("无效输入，请输入 y 或 n。");
                    }
                }
                DeleteIndexResponse resp = deleteIndex(client, workspaceId, indexId);
                if (resp.getBody().getStatus().equals("200")) {
                    System.out.println("知识库" + indexId + "删除成功！");
                } else {
                    ObjectMapper mapper = new ObjectMapper();
                    System.out.println("发生错误：" + mapper.writeValueAsString(resp.getBody()));
                }
            } else {
                System.out.println("无效的选项，程序退出。");
            }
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
use AlibabaCloud\SDK\Bailian\V20231229\Models\DeleteIndexRequest;
use AlibabaCloud\SDK\Bailian\V20231229\Models\ListIndicesRequest;
use \Exception;

use Darabonba\OpenApi\Models\Config;

class KnowledgeBaseManage {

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
     * 获取指定业务空间下一个或多个知识库的详细信息
     *
     * @param Bailian $client 客户端对象（Client）
     * @param string $workspaceId 业务空间ID
     * @return ListIndicesResponse 阿里云百炼服务的响应
     * @throws Exception
     */
    public static function listIndices($client, $workspaceId, $page) {
        $headers = [];
        $listIndicesRequest = new ListIndicesRequest(['pageNumber' => (string) $page, 'pageSize' => '10']);
        $runtime = new RuntimeOptions([]);
        // 调用客户端方法
        return $client->listIndicesWithOptions($workspaceId, $listIndicesRequest, $headers, $runtime);
    }

    /**
     * 永久性删除指定的知识库
     *
     * @param Bailian $client 客户端对象（Client）
     * @param string $workspaceId 业务空间ID
     * @param string $indexId 知识库ID
     * @return mixed 阿里云百炼服务的响应
     * @throws Exception
     */
    public static function deleteIndex($client, $workspaceId, $indexId) {
        $headers = [];
        $deleteIndexRequest = new DeleteIndexRequest([
            "indexId" => $indexId
        ]);
        $runtime = new RuntimeOptions([]);
        return $client->deleteIndexWithOptions($workspaceId, $deleteIndexRequest, $headers, $runtime);
    }

    /**
     * 主函数
     */
    public static function main($args) {
        if (!self::checkEnvironmentVariables()) {
            echo "环境变量校验未通过。\n";
            return;
        }

        try {
            echo "请选择要执行的操作：\n1. 查看知识库\n2. 删除知识库\n请输入选项（1或2）：";
            $startOption = trim(fgets(STDIN));
            $client = self::createClient();
            if ($startOption === "1") {
                // 查看知识库
                echo "\n执行查看知识库\n";
                $workspaceId = getenv("WORKSPACE_ID");
                for ($page = 1; ; ++$page) {
                    $body = self::listIndices($client, $workspaceId, $page)->body;
                    $data = $body->data;
                    if (!$body->success || !$data || $data->pageNumber != $page || !isset($data->totalCount) || !$data->pageSize)
                        throw new \RuntimeException("ListIndices failed or returned an unexpected page");
                    if ($data->totalCount && empty($data->indices))
                        throw new \RuntimeException("Empty page. Check for changes and retry.");
                    foreach ($data->indices ?? [] as $row) {
                        echo $row->id . "  " . $row->name . "\n";
                    }
                    echo "Page $page, total {$data->totalCount}\n";
                    if ($page * $data->pageSize >= $data->totalCount) break;
                }
            } elseif ($startOption === "2") {
                echo "\n执行删除知识库\n";
                $workspaceId = getenv("WORKSPACE_ID");
                $indexId = readline("请输入知识库ID："); // 即 CreateIndex 接口返回的 Data.Id，您也可以在阿里云百炼控制台的知识库页面获取。
                // 删除前二次确认
                while (true) {
                    $confirm = strtolower(trim(readline("您确定要永久性删除该知识库 $indexId 吗？(y/n): ")));
                    if ($confirm === 'y') {
                        break;
                    } elseif ($confirm === 'n') {
                        echo "已取消删除操作。\n";
                        return;
                    } else {
                        echo "无效输入，请输入 y 或 n。\n";
                    }
                }
                $response = self::deleteIndex($client, $workspaceId, $indexId);
                if ($response->body->status == "200")
                    echo "知识库" . $indexId . "删除成功！\n";
                else
                    echo "发生错误：" . json_encode($response->body) . "\n";
            } else {
                echo "无效的选项，程序退出。\n";
            }
        } catch (Exception $e) {
            echo "发生错误：" . $e->getMessage() . "\n";
        }
    }
}
$path = __DIR__ . '/vendor/autoload.php';
if (file_exists($path)) {
    require_once $path;
}
KnowledgeBaseManage::main(array_slice($argv, 1));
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

class KbManage {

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
     * 获取指定业务空间下一个或多个知识库的详细信息
     * @param {import('@alicloud/bailian20231229').default} client 客户端（Client）
     * @param {string} workspaceId 业务空间ID
     * @returns {Promise<bailian20231229.ListIndicesResponse>} 阿里云百炼服务的响应
     */
    static async listIndices(client, workspaceId, page) {
        /** @type {Record<string,string>} */ const headers = {};
        const listIndicesRequest = new bailian20231229.ListIndicesRequest({ pageNumber: String(page), pageSize: '10' });
        const runtime = new Util.RuntimeOptions({});
        return await client.listIndicesWithOptions(workspaceId, listIndicesRequest, headers, runtime);
    }

    /**
     * 永久性删除指定的知识库
     * @param {import('@alicloud/bailian20231229').default} client 客户端（Client）
     * @param {string} workspaceId 业务空间ID
     * @param {string} indexId 知识库ID
     * @returns {Promise<bailian20231229.DeleteIndexResponse>} 阿里云百炼服务的响应
     */
    static async deleteIndex(client, workspaceId, indexId) {
        /** @type {Record<string,string>} */ const headers = {};
        const deleteIndexRequest = new bailian20231229.DeleteIndexRequest({
            indexId
        });
        const runtime = new Util.RuntimeOptions({});
        return await client.deleteIndexWithOptions(workspaceId, deleteIndexRequest, headers, runtime);
    }

    /**
     * 使用阿里云百炼服务执行操作（查看或删除知识库）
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
            const startOption = await new Promise((resolve) => {
                readline.question("请选择要执行的操作：\n1. 查看知识库\n2. 删除知识库\n请输入选项（1或2）：", (ans) => {
                    resolve(ans.trim());
                });
            });

            if (startOption === '1') {
                console.log("\n执行查看知识库");
                const workspaceId = process.env.WORKSPACE_ID;
                const client = this.createClient();
                for (let page = 1; ; page++) {
                    const { body } = await this.listIndices(client, workspaceId, page);
                    const data = body.data;
                    if (!body.success || data?.pageNumber !== page || data.totalCount == null || !data.pageSize)
                        throw new Error("ListIndices failed or returned an unexpected page");
                    if (data.totalCount && !data.indices?.length) throw new Error("Empty page. Check for changes and retry.");
                    for (const row of data.indices || []) console.log(row.id, row.name);
                    console.log(`Page ${page}, total ${data.totalCount}`);
                    if (page * data.pageSize >= data.totalCount) break;
                }
            } else if (startOption === '2') {
                console.log("\n执行删除知识库");
                const workspaceId = process.env.WORKSPACE_ID;
                const indexId = await new Promise((resolve) => {
                    readline.question("请输入知识库ID：", (ans) => { // 即 CreateIndex 接口返回的 Data.Id，您也可以在阿里云百炼控制台的知识库页面获取。
                        resolve(ans.trim());
                    });
                });
                // 删除前二次确认
                let confirm = '';
                while (confirm !== 'y' && confirm !== 'n') {
                    confirm = (await new Promise((resolve) => {
                        readline.question(`您确定要永久性删除该知识库 ${indexId} 吗？(y/n): `, (ans) => {
                            resolve(ans.trim().toLowerCase());
                        });
                    })).toLowerCase();
                    if (confirm === 'n') {
                        console.log("已取消删除操作。");
                        return;
                    } else if (confirm !== 'y') {
                        console.log("无效输入，请输入 y 或 n。");
                    }
                }
                const client = this.createClient();
                const resp = await this.deleteIndex(client, workspaceId, indexId);
                if (resp.body.status == '200')
                    console.log(`知识库${indexId}删除成功！`);
                else {
                    const errInfo = JSON.stringify(resp.body);
                    console.error(`发生错误：${errInfo}`)
                }
            } else {
                console.log("无效的选项，程序退出。");
            }
        } catch (err) {
            console.error(`发生错误：${err.message}`);
        } finally {
            readline.close();
        }
    }
}

exports.KbManage = KbManage;
KbManage.main(process.argv.slice(2));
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
    public class KnowledgeBaseManage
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
        /// 获取指定业务空间下一个或多个知识库的详细信息。
        /// </summary>
        /// <param name="client">客户端（Client）</param>
        /// <param name="workspaceId">业务空间ID</param>
        /// <returns>阿里云百炼服务的响应</returns>
        public static AlibabaCloud.SDK.Bailian20231229.Models.ListIndicesResponse ListIndices(AlibabaCloud.SDK.Bailian20231229.Client client, string workspaceId, int page)
        {
            var headers = new Dictionary<string, string>() { };
            var listIndicesRequest = new Bailian20231229.Models.ListIndicesRequest { PageNumber = page.ToString(), PageSize = "10" };
            var runtime = new AlibabaCloud.TeaUtil.Models.RuntimeOptions();
            return client.ListIndicesWithOptions(workspaceId, listIndicesRequest, headers, runtime);
        }

        /// <summary>
        /// 永久性删除指定的知识库。
        /// </summary>
        /// <param name="client">客户端（Client）</param>
        /// <param name="workspaceId">业务空间ID</param>
        /// <param name="indexId">知识库ID</param>
        /// <returns>阿里云百炼服务的响应</returns>
        public static AlibabaCloud.SDK.Bailian20231229.Models.DeleteIndexResponse DeleteIndex(AlibabaCloud.SDK.Bailian20231229.Client client, string workspaceId, string indexId)
        {
            var headers = new Dictionary<string, string>() { };
            var deleteIndexRequest = new Bailian20231229.Models.DeleteIndexRequest
            {
                IndexId = indexId
            };
            var runtime = new AlibabaCloud.TeaUtil.Models.RuntimeOptions();
            return client.DeleteIndexWithOptions(workspaceId, deleteIndexRequest, headers, runtime);
        }

        /// <summary>
        /// 主函数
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
                Console.Write("请选择要执行的操作：\n1. 查看知识库\n2. 删除知识库\n请输入选项（1或2）：");
                string startOption = Console.ReadLine();
                if (startOption == "1")
                {
                    Console.WriteLine("\n执行查看知识库");
                    string workspaceId = Environment.GetEnvironmentVariable("WORKSPACE_ID");
                    Bailian20231229.Client client = CreateClient();
                    for (int page = 1; ; page++)
                    {
                        var body = ListIndices(client, workspaceId, page).Body;
                        var data = body.Data;
                        if (body.Success != true || data?.PageNumber != page || data.TotalCount == null || !(data.PageSize > 0))
                            throw new Exception("ListIndices failed or returned an unexpected page");
                        if (data.TotalCount > 0 && (data.Indices == null || data.Indices.Count == 0))
                            throw new Exception("Empty page. Check for changes and retry.");
                        if (data.Indices != null)
                            foreach (var row in data.Indices) Console.WriteLine($"{row.Id}  {row.Name}");
                        Console.WriteLine($"Page {page}, total {data.TotalCount}");
                        if ((long)page * data.PageSize >= data.TotalCount) break;
                    }
                }
                else if (startOption == "2")
                {
                    Console.WriteLine("\n执行删除知识库");
                    string workspaceId = Environment.GetEnvironmentVariable("WORKSPACE_ID");
                    Console.Write("请输入知识库ID："); // 即 CreateIndex 接口返回的 Data.Id，您也可以在阿里云百炼控制台的知识库页面获取。
                    string indexId = Console.ReadLine();
                    // 删除前二次确认
                    while (true)
                    {
                        Console.Write($"您确定要永久性删除该知识库 {indexId} 吗？(y/n): ");
                        string confirm = Console.ReadLine()?.ToLower();
                        if (confirm == "y")
                        {
                            break;
                        }
                        else if (confirm == "n")
                        {
                            Console.WriteLine("已取消删除操作。");
                            return;
                        }
                        else
                        {
                            Console.WriteLine("无效输入，请输入 y 或 n。");
                        }
                    }
                    Bailian20231229.Client client = CreateClient();
                    Bailian20231229.Models.DeleteIndexResponse resp = DeleteIndex(client, workspaceId, indexId);
                    if (resp.Body.Status == "200")
                    {
                        Console.WriteLine($"知识库{indexId}删除成功！");
                    }
                    else
                    {
                        var mapper = new JsonSerializerSettings { Formatting = Formatting.Indented };
                        string errInfo = JsonConvert.SerializeObject(resp.Body, mapper);
                        Console.WriteLine($"发生错误：{errInfo}");
                    }
                }
                else
                {
                    Console.WriteLine("无效的选项，程序退出。");
                    return;
                }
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
	// 必要的环境变量及其描述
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

// listIndices 获取指定业务空间下一个或多个知识库的详细信息。
//
// 参数:
//   - client      *bailian20231229.Client: 客户端（Client）。
//   - workspaceId string: 业务空间ID。
//
// 返回:
//   - *bailian20231229.ListIndicesResponse: 阿里云百炼服务的响应。
//   - error: 错误信息。
func listIndices(client *bailian20231229.Client, workspaceId string, page int) (_result *bailian20231229.ListIndicesResponse, _err error) {
	headers := make(map[string]*string)
	listIndicesRequest := &bailian20231229.ListIndicesRequest{PageNumber: tea.String(fmt.Sprint(page)), PageSize: tea.String("10")}
	runtime := &util.RuntimeOptions{}
	return client.ListIndicesWithOptions(tea.String(workspaceId), listIndicesRequest, headers, runtime)
}

// deleteIndex 永久性删除指定的知识库。
//
// 参数:
//   - client      *bailian20231229.Client: 客户端（Client）。
//   - workspaceId string: 业务空间ID。
//   - indexId     string: 知识库ID。
//
// 返回:
//   - *bailian20231229.DeleteIndexResponse: 阿里云百炼服务的响应。
//   - error: 错误信息。
func deleteIndex(client *bailian20231229.Client, workspaceId, indexId string) (_result *bailian20231229.DeleteIndexResponse, _err error) {
	headers := make(map[string]*string)
	deleteIndexRequest := &bailian20231229.DeleteIndexRequest{
		IndexId: tea.String(indexId),
	}
	runtime := &util.RuntimeOptions{}
	return client.DeleteIndexWithOptions(tea.String(workspaceId), deleteIndexRequest, headers, runtime)

}

// 主函数。
func main() {
	if !checkEnvironmentVariables() {
		fmt.Println("环境变量校验未通过。")
		return
	}

	scanner := bufio.NewScanner(os.Stdin)
	fmt.Print("请选择要执行的操作：\n1. 查看知识库\n2. 删除知识库\n请输入选项（1或2）：")

	// 确保读取输入
	if !scanner.Scan() {
		fmt.Println("无法读取输入。")
		return
	}
	startOption := scanner.Text()

	client, err := createClient()
	if err != nil {
		fmt.Println("创建客户端失败:", err)
		return
	}

	if strings.TrimSpace(startOption) == "1" {
		fmt.Println("\n执行查看知识库")
		workspaceId := os.Getenv("WORKSPACE_ID")
		for page := 1; ; page++ {
			resp, err := listIndices(client, workspaceId, page)
			if err != nil {
				fmt.Println("ListIndices failed:", err)
				return
			}
			data := resp.Body.Data
			if !tea.BoolValue(resp.Body.Success) || data == nil || int(tea.Int32Value(data.PageNumber)) != page || data.TotalCount == nil || tea.Int32Value(data.PageSize) <= 0 {
				fmt.Println("ListIndices failed or returned an unexpected page")
				return
			}
			if *data.TotalCount > 0 && len(data.Indices) == 0 {
				fmt.Println("Empty page. Check for changes and retry.")
				return
			}
			for _, row := range data.Indices {
				fmt.Println(tea.StringValue(row.Id), tea.StringValue(row.Name))
			}
			fmt.Printf("Page %d, total %d\n", page, *data.TotalCount)
			if page*int(*data.PageSize) >= int(*data.TotalCount) {
				break
			}
		}
	} else if strings.TrimSpace(startOption) == "2" {
		fmt.Println("\n执行删除知识库")
		workspaceId := os.Getenv("WORKSPACE_ID")
		fmt.Print("请输入知识库ID：")
		if !scanner.Scan() {
			fmt.Println("无法读取知识库ID。")
			return
		}
		indexId := scanner.Text()
		for {
			fmt.Printf("您确定要永久性删除该知识库 %s 吗？(y/n): ", indexId)
			if !scanner.Scan() {
				fmt.Println("无法读取确认输入。")
				return
			}
			confirm := strings.ToLower(strings.TrimSpace(scanner.Text()))

			if confirm == "y" {
				break
			} else if confirm == "n" {
				fmt.Println("已取消删除操作。")
				return
			} else {
				fmt.Println("无效输入，请输入 y 或 n。")
			}
		}
		resp, err := deleteIndex(client, workspaceId, indexId)
		if err != nil {
			fmt.Println("删除知识库失败:", err)
		} else {
			if tea.StringValue(resp.Body.Status) == "200" {
				fmt.Printf("知识库 %s 删除成功！\n", indexId)
			} else {
				fmt.Println(resp.Body)
			}
		}
	} else {
		fmt.Println("无效的选项，程序退出。")
	}
}
```

[查看分步说明](#52dedfee39zza)

<a id="确认知识库类型"></a>

<a id="check-type"></a>

## 确认知识库类型

百炼 OpenAPI `2023-12-29` 使用 [ListIndices](api-bailian-2023-12-29-listindices-c555173be752eaaf.md) 查询知识库列表，没有提供 `DescribeIndex`。响应中的 `StructureType` 表示数据结构。`unstructured` 既可能对应文档搜索，也可能对应从文件导入的图片问答或音视频搜索。

要确认能否检索图片，请核对[创建知识库](api-bailian-2023-12-29-createindex-8bc613c75f8af371.md)时的 `knowledgeType` 和 `knowledgeScene`，并检查是否建立了图片索引。图片问答对应 `image` 和 `image_qa`。列表中没有这两个字段时，不能据此判断创建时是否传过。

<a id="管理知识库"></a>

<a id="52dedfee39zza"></a>

## 管理知识库

<a id="查看知识库"></a>

<a id="33ab40c8b7zdy"></a>

### 查看知识库

要查看给定业务空间下的一个或多个知识库的信息，可以调用[ListIndices接口](api-bailian-2023-12-29-listindices-c555173be752eaaf.md)。

-   **client：**[如何获取client](sdk-create-a4857e0f5751242b.md#a8ce8e7788gmh)
    
-   **workspace\_id：**[如何获取业务空间ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)
    
    > 子账号只能查看自己[已加入的业务空间](../model-user-guide/security-and-compliance/permission-management-overview.md#dac6676deelh2)中的知识库。
    

> **重要**
>
> -   子账号调用本示例前需获取[API权限](../model-user-guide/security-and-compliance/permission-management-overview.md#4adcb2854f9rv)（AliyunBailianDataFullAccess策略）。
> -   本示例支持[在线调试](https://api.aliyun.com/api/bailian/2023-12-29/ListIndices)及多语言[代码示例生成](https://api.aliyun.com/api/bailian/2023-12-29/ListIndices?lang=JAVA&tab=DEMO)。

**`ListIndices`** 见[管理知识库完整示例](#example-manage)。

-   Python 函数 `list_indices`，Go 函数 `listIndices`。
-   类的静态方法：Java、PHP、Node.js 使用 `listIndices`，C# 使用 `ListIndices`。

从第 1 页开始，每次请求 10 条。用 `Data.Indices[].Id` 区分同名知识库。当返回的 `PageNumber` 乘以 `PageSize` 达到 `TotalCount` 时结束。若查询期间有新增或删除，请重新核对。

<a id="accordion-请求示例"></a>

请求示例

<a id="code-block"></a>

```json
{
  "WorkspaceId": "llm-xxxxxxxxxxxxxxxx",
  "PageNumber": 1,
  "PageSize": 10
}
```

<a id="accordion-响应示例"></a>

响应示例

<a id="code-block-2"></a>

```json
{
  "Status": "200",
  "RequestId": "5ACB2EB3-6C9A-5B0F-8E60-3FBE7EXXXXXX",
  "Message": "success",
  "Data": {
    "TotalCount": 1,
    "PageSize": 10,
    "PageNumber": 1,
    "Indices": [
      {
        "DocumentIds": [
          "file_0b21e0a852cd40cd9741c54fefbb61cd_10xxxxxx"
        ],
        "Description": "",
        "OverlapSize": 100,
        "SinkInstanceId": "gp-2zegk3i6ca4xxxxxx",
        "SourceType": "DATA_CENTER_FILE",
        "RerankModelName": "gte-rerank-hybrid",
        "SinkRegion": "cn-beijing",
        "Name": "百炼手机知识库",
        "ChunkSize": 500,
        "EmbeddingModelName": "text-embedding-v2",
        "RerankMinScore": 0.01,
        "Id": "mymxbdxxxx",
        "SinkType": "BUILT_IN",
        "Separator": " |,|，|。|？|！|\n|\\?|\\!"
      }
    ]
  },
  "Code": "Success",
  "Success": true
}
```

<a id="删除知识库"></a>

<a id="3fb0970bd7enw"></a>

### 删除知识库

要永久性删除某个知识库，可以调用[DeleteIndex接口](api-bailian-2023-12-29-deleteindex-500502bd6df1c49c.md)。删除前，请[解除该知识库关联的所有阿里云百炼应用](../application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-knowledge-base.md)（仅可通过阿里云百炼控制台操作），否则会删除失败。

-   **client：**[如何获取client](sdk-create-a4857e0f5751242b.md#a8ce8e7788gmh)
    
-   **workspace\_id：**[如何获取业务空间ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)
    
    > 子账号只能删除自己[已加入的业务空间](../model-user-guide/security-and-compliance/permission-management-overview.md#dac6676deelh2)中的知识库。
    
-   **index\_id：**请传入[初始化知识库](sdk-create-a4857e0f5751242b.md#8b13d5395ftzn)时接口返回的`Data.Id`。
    

请注意：本操作不会删除您已[添加至类目中](sdk-upload-41fd1d2aa87aeab1.md#50a3954544lxk)的文件。

> **重要**
>
> -   子账号调用本示例前需获取[API权限](../model-user-guide/security-and-compliance/permission-management-overview.md#4adcb2854f9rv)（AliyunBailianDataFullAccess策略）。
> -   本示例支持[在线调试](https://api.aliyun.com/api/bailian/2023-12-29/DeleteIndex)及多语言[代码示例生成](https://api.aliyun.com/api/bailian/2023-12-29/DeleteIndex?lang=JAVA&tab=DEMO)。

**`DeleteIndex`** 见[管理知识库完整示例](#example-manage)。

-   Python 函数 `delete_index`，Go 函数 `deleteIndex`。
-   类的静态方法：Java、PHP、Node.js 使用 `deleteIndex`，C# 使用 `DeleteIndex`。

核对知识库名称和 ID，确认后传入业务空间 ID 和 `index_id` 永久删除知识库。检查响应中的 `Success` 和 `Status` 确认结果。

<a id="accordion-请求示例-2"></a>

请求示例

<a id="code-block-3"></a>

```json
{
  "IndexId": "mymxbdxxxx",
  "WorkspaceId": "llm-xxxxxxxxxxxxxxxx"
}
```

<a id="accordion-响应示例-2"></a>

响应示例

<a id="code-block-4"></a>

```json
{
  "Status": "200",
  "Message": "success",
  "RequestId": "118CB681-75AA-583B-8D84-25440CXXXXXX",
  "Code": "Success",
  "Success": true
}
```

<a id="检查跨库引用并清理源文件"></a>

<a id="source-file"></a>

## 检查跨库引用并清理源文件

如果只想从某个知识库移除文档，调用 [DeleteIndexDocument](api-bailian-2023-12-29-deleteindexdocument-0792a83f5a741348.md)。[DeleteFile](api-bailian-2023-12-29-deletefile-7e0409a458195fe2.md) 删除数据集中的源文件，不会清除已构建的索引。

1.  在目标业务空间中核对 `AddFile` 返回的 `FileId`。文件可能同名，不要根据文件名判断引用关系。
2.  用 [ListIndices](api-bailian-2023-12-29-listindices-c555173be752eaaf.md) 分页获取知识库 ID，再对每个文档搜索类知识库分页调用 [ListIndexDocuments](api-bailian-2023-12-29-listindexdocuments-9f0db0388c421903.md)，用 `Data.Documents[].Id` 匹配 `FileId`。追加的文件可能没有出现在 `ListIndices` 的 `DocumentIds` 中。
3.  下方 Python 示例使用[已配置的凭据](rag-knowledge-base-openapi-sdk-9fd2b17f7fd77878.md#71fcfbd434agq)。设置 `FILE_ID` 后运行，直接按回车保留文件。发现引用或查询失败时，程序停止。

**检查范围只覆盖当前账号可见的文档搜索类知识库。** 无法确认权限范围、存在其他类型的知识库或仍有同步任务时，请保留源文件并联系管理员核查。确认测试文件已备份、没有其他使用方且检查期间没有新增引用后，才输入 `DELETE`、一个空格和完整的文件 ID。

<a id="code-block-5"></a>

```python
import os
import time

from alibabacloud_bailian20231229 import models
from alibabacloud_bailian20231229.client import Client
from alibabacloud_tea_openapi.models import Config

workspace = os.environ["WORKSPACE_ID"]
file_id = os.environ["FILE_ID"].strip()
if not file_id:
    raise ValueError("Set FILE_ID to the test file ID.")
client = Client(Config(
    access_key_id=os.environ["ALIBABA_CLOUD_ACCESS_KEY_ID"],
    access_key_secret=os.environ["ALIBABA_CLOUD_ACCESS_KEY_SECRET"],
    endpoint="bailian.cn-beijing.aliyuncs.com",
))


def pages(fetch, field):
    page, total, seen = 1, None, set()
    while True:
        time.sleep(0.35)
        body = fetch(page).body
        data = body.data
        if not body.success or not data or data.page_number != page or data.total_count is None:
            raise RuntimeError("Incomplete scan. Keep the source file.")
        if total is not None and total != data.total_count:
            raise RuntimeError("The list changed. Run the check again.")
        total = data.total_count
        rows = getattr(data, field) or []
        for row in rows:
            if not row.id or row.id in seen:
                raise RuntimeError("Missing or duplicate ID. Keep the source file.")
            seen.add(row.id)
            yield row
        if len(seen) == total:
            return
        if not rows or len(seen) > total:
            raise RuntimeError("Unexpected page. Keep the source file.")
        page += 1


def check_references():
    def libraries(page):
        return client.list_indices(workspace, models.ListIndicesRequest(
            page_number=str(page), page_size="10"))

    for kb in pages(libraries, "indices"):
        if file_id in (kb.document_ids or []):
            raise RuntimeError(f"Check knowledge base {kb.id}. Keep the source file.")
        if not kb.structure_type:
            raise RuntimeError("Unknown knowledge base type. Keep the source file.")
        if kb.structure_type.lower() != "unstructured":
            continue

        def documents(page):
            return client.list_index_documents(workspace, models.ListIndexDocumentsRequest(
                index_id=kb.id, page_number=page, page_size=100))

        for doc in pages(documents, "documents"):
            if doc.id == file_id and doc.status != "DELETED":
                raise RuntimeError(f"Referenced by {kb.id}. Keep the source file.")


def main():
    source = client.describe_file(workspace, file_id, models.DescribeFileRequest()).body
    if not source.success or not source.data or source.data.file_id != file_id:
        raise RuntimeError("Cannot verify the source file.")
    print(workspace, source.data.file_name, file_id)
    check_references()
    print("No matching references found in visible document search knowledge bases.")
    if input("Press Enter to keep the file, or type DELETE followed by a space and its ID: ") != "DELETE " + file_id:
        print("No file deleted.")
        return
    result = client.delete_file(file_id, workspace, models.DeleteFileRequest()).body
    if not result.success or not result.data or result.data.file_id != file_id:
        raise RuntimeError("Check DeleteFile status before retrying.")
    print("Source file deleted.")


if __name__ == "__main__":
    main()
```
