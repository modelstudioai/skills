---
source_url: https://help.aliyun.com/zh/model-studio/rag/sdk-upload
---

# 上传和解析文件

用阿里云 OpenAPI SDK 上传和解析文件。

已有本地文件或文件 URL 时，先把文件上传到目标业务空间。上传成功后还要调用 `AddFile` 注册文件，再用 `DescribeFile` 查询解析状态。

运行前，先[安装 SDK 并配置 AccessKey 和业务空间](rag-knowledge-base-openapi-sdk-9fd2b17f7fd77878.md#71fcfbd434agq)。

本页提供分步代码。要从本地文件一次完成上传、解析和建库，请运行[建库示例](sdk-create-a4857e0f5751242b.md#example-create)。

Go 示例使用 `github.com/go-resty/resty/v2`。将选中的示例单独保存为 `main.go`，在当前 Go 模块中运行 `go mod tidy` 安装依赖。

<a id="上传知识库文件"></a>

<a id="4b4a1236aalno"></a>

## 上传知识库文件

<a id="1-申请文件上传租约"></a>

<a id="30d77d8d0a9n1"></a>

### 1\. 申请文件上传租约

在创建知识库前，您需先将文件上传至**同一业务空间**，作为知识库的知识来源。上传文件前，需调用[ApplyFileUploadLease接口](api-bailian-2023-12-29-applyfileuploadlease-39e8ca15e0e9561a.md)申请一个文件上传租约。该租约是一个临时的授权，允许您在限定时间内（有效期为分钟级）上传文件。

-   **workspace\_id：**[如何获取业务空间ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)
    
-   **category\_id：**本示例中，请传入`default`。阿里云百炼使用类目管理您上传的文件，系统会自动创建一个默认类目。您亦可调用[AddCategory接口](api-bailian-2023-12-29-addcategory-e2fe0e0435ed504e.md)创建新类目，并获取对应的`category_id`。
    
-   **file\_name：**请传入上传文件的名称（包括后缀）。其值必须与实际文件名一致。例如，实际上传文件的文件名为 `阿里云百炼系列手机产品介绍.docx` 时，`file_name` 传入 `阿里云百炼系列手机产品介绍.docx`。
    
-   **file\_md5：**请传入上传文件的MD5值（但当前阿里云不对该值进行校验，便于您使用URL地址上传文件）。
    
    > 以Python为例，MD5值可使用hashlib模块获取。其他语言请参见[完整示例代码](sdk-create-a4857e0f5751242b.md#example-create)。
    
    <a id="accordion-代码示例"></a>
    
    代码示例
    
    <a id="code-block"></a>
    
    ```python
    import hashlib
    
    def calculate_md5(file_path):
        """
        计算文件的MD5值。
    
        参数:
            file_path (str): 文件本地路径。
    
        返回:
            str: 文件的MD5值。
        """
        md5_hash = hashlib.md5()
    
        # 以二进制形式读取文件
        with open(file_path, "rb") as f:
            # 按块读取文件，避免大文件占用过多内存
            for chunk in iter(lambda: f.read(4096), b""):
                md5_hash.update(chunk)
    
        return md5_hash.hexdigest()
    
    # 使用示例
    file_path = "请替换为您需要上传文件的实际本地路径，例如/xxx/xxx/xxx/阿里云百炼系列手机产品介绍.docx"
    md5_value = calculate_md5(file_path)
    print(f"文件的MD5值为: {md5_value}")
    ```
    
    将代码中的`file_path`变量替换为文件的实际本地路径后运行，即可获取目标文件的MD5值（下方为示例值）：
    
    <a id="code-block-2"></a>
    
    ```text
    文件的MD5值为: 2ef7361ea907f3a1b91e3b9936f5643a
    ```
    
-   **file\_size：**请传入上传文件的字节大小。
    
    > 以Python为例，该值可使用os模块获取。其他语言请参见[完整示例代码](sdk-create-a4857e0f5751242b.md#example-create)。
    
    <a id="accordion-代码示例-2"></a>
    
    代码示例
    
    <a id="code-block-3"></a>
    
    ```python
    import os
    
    def get_file_size(file_path: str) -> int:
        """
        获取文件的字节大小（以字节为单位）。
    
        参数:
            file_path (str): 文件的实际本地路径。
    
        返回:
            int: 文件大小（以字节为单位）。
        """
        return os.path.getsize(file_path)
    
    # 使用示例
    file_path = "请替换为您需要上传文件的实际本地路径，例如/xxx/xxx/xxx/阿里云百炼系列手机产品介绍.docx"
    file_size = get_file_size(file_path)
    print(f"文件的字节大小为: {file_size}")
    ```
    
    将代码中的`file_path`变量替换为文件的实际本地路径后运行，即可获取目标文件的字节大小（下方为示例值）：
    
    <a id="code-block-4"></a>
    
    ```text
    文件的字节大小为: 14015
    ```
    

申请临时上传租约成功后，您将获得：

-   **一组临时上传参数：**
    -   `Data.FileUploadLeaseId`
    -   `Data.Param.Method`
    -   `Data.Param.Headers`中的`X-bailian-extra`
    -   `Data.Param.Headers`中的`Content-Type`
-   **一个临时上传URL：**`Data.Param.Url`
    

您将在下一步中用到它们。

> **重要**
>
> -   子账号调用本示例前需获取[API权限](../model-user-guide/security-and-compliance/permission-management-overview.md#4adcb2854f9rv)（AliyunBailianDataFullAccess策略）。
> -   本示例支持[在线调试](https://api.aliyun.com/api/bailian/2023-12-29/ApplyFileUploadLease)及多语言[代码示例生成](https://api.aliyun.com/api/bailian/2023-12-29/ApplyFileUploadLease?lang=JAVA&tab=DEMO)。

**`ApplyFileUploadLease`** 见[创建知识库完整示例](sdk-create-a4857e0f5751242b.md#example-create)。

-   Python 函数 `apply_lease`，Go 函数 `ApplyLease`。
-   类的静态方法：Java、PHP、Node.js 使用 `applyLease`，C# 使用 `ApplyLease`。

传入类目 ID、文件名、MD5 值和字节数。用 `Data.Param` 中的 URL、方法和请求头上传文件，并保存 `Data.FileUploadLeaseId` 供 `AddFile` 使用。

<a id="accordion-请求示例"></a>

请求示例

<a id="code-block-5"></a>

```json
{
  "CategoryId": "default",
  "FileName": "阿里云百炼系列手机产品介绍.docx",
  "Md5": "2ef7361ea907f3a1b91e3b9936f5643a",
  "SizeInBytes": "14015",
  "WorkspaceId": "llm-xxxxxxxxxxxxxxxx"
}
```

<a id="accordion-响应示例"></a>

响应示例

以下预签名 URL 已过期。URL 和租约 ID（`Data.FileUploadLeaseId`）等脱敏值仅用于展示响应结构，实际上传和添加文件时请使用上一步调用 `ApplyFileUploadLease` 实时返回的值。

<a id="code-block-6"></a>

```json
{
  "RequestId": "778C0B3B-59C2-5FC1-A947-36EDD1XXXXXX",
  "Success": true,
  "Message": "",
  "Code": "success",
  "Status": "200",
  "Data": {
    "FileUploadLeaseId": "1e6a159107384782be5e45ac4759b247.1719325231035",
    "Type": "HTTP",
    "Param": {
      "Method": "PUT",
      "Url": "https://example.com/temporary-upload-url",
      "Headers": {
        "X-bailian-extra": "<temporary-value>",
        "Content-Type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
      }
    }
  }
}
```

<a id="2-上传文件到临时存储"></a>

<a id="b02222f5a73qq"></a>

### 2\. 上传文件到临时存储

取得上传租约后，您即可使用租约中的临时上传参数和临时上传URL，将本地存储或可通过公网访问的文件上传至阿里云百炼服务器。请注意，每个业务空间最多支持10万个文件。目前支持上传的格式包括：PDF、DOCX、DOC、TXT、Markdown、PPTX、PPT、XLSX、XLS、HTML、PNG、JPG、JPEG、BMP 和 GIF。

-   **pre\_signed\_url：**请传入[申请文件上传租约](#30d77d8d0a9n1)时接口返回的`Data.Param.Url`。
    
    > 该 URL 为预签名 URL，不支持 FormData 方式上传，需使用二进制方式上传（详见示例代码）。
    
-   **请求头**。将同一次租约 `Data.Param.Headers` 中的 `X-bailian-extra` 和 `Content-Type` 填入示例。Python、Java 和 C# 在上传函数内设置这两个值。PHP、Node.js 和 Go 通过 `headers` 参数传入。
    

> **重要**
>
> 本示例不支持在线调试和多语言示例代码生成。

<a id="sec-tabs"></a>

<a id="本地上传"></a>

<a id="本地上传-h4"></a>

#### 本地上传

<a id="fig-code-group"></a>

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
import requests
from urllib.parse import urlparse

def upload_file(pre_signed_url, file_path):
    """
    将本地文件上传至临时存储。

    参数:
        pre_signed_url (str): 上传租约中的URL。
        file_path (str): 文件本地路径。

    返回:
        阿里云百炼服务的响应。
    """
    try:
        # 设置请求头
        headers = {
            "X-bailian-extra": "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中X-bailian-extra字段的值",
            "Content-Type": "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中Content-Type字段的值（返回空值时，传空值即可）"
        }

        # 读取文件并上传
        with open(file_path, 'rb') as file:
            # 下方设置请求方法用于文件上传，需与您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param中Method字段的值一致
            response = requests.put(pre_signed_url, data=file, headers=headers)

        # 检查响应状态码
        if response.status_code == 200:
            print("File uploaded successfully.")
        else:
            print(f"Failed to upload the file. ResponseCode: {response.status_code}")

    except Exception as e:
        print(f"An error occurred: {str(e)}")

if __name__ == "__main__":

    pre_signed_url_or_http_url = "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param中Url字段的值"

    # 将本地文件上传至临时存储
    file_path = "请替换为您需要上传文件的实际本地路径（以Linux为例：/xxx/xxx/阿里云百炼系列手机产品介绍.docx）"
    upload_file(pre_signed_url_or_http_url, file_path)
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
import java.io.DataOutputStream;
import java.io.FileInputStream;
import java.net.HttpURLConnection;
import java.net.URL;

public class UploadFile {
    public static void uploadFile(String preSignedUrl, String filePath) {
        HttpURLConnection connection = null;
        try {
            // 创建URL对象
            URL url = new URL(preSignedUrl);
            connection = (HttpURLConnection) url.openConnection();
            // 设置请求方法用于文件上传，需与您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param中Method字段的值一致
            connection.setRequestMethod("PUT");
            // 允许向connection输出，因为这个连接是用于上传文件的
            connection.setDoOutput(true);
            connection.setRequestProperty("X-bailian-extra", "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中X-bailian-extra字段的值");
            connection.setRequestProperty("Content-Type", "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中Content-Type字段的值（返回空值时，传空值即可）");
            // 读取文件并通过连接上传
            try (DataOutputStream outStream = new DataOutputStream(connection.getOutputStream());
                 FileInputStream fileInputStream = new FileInputStream(filePath)) {
                byte[] buffer = new byte[4096];
                int bytesRead;
                while ((bytesRead = fileInputStream.read(buffer)) != -1) {
                    outStream.write(buffer, 0, bytesRead);
                }
                outStream.flush();
            }
            // 检查响应
            int responseCode = connection.getResponseCode();
            if (responseCode == HttpURLConnection.HTTP_OK) {
                // 文件上传成功处理
                System.out.println("File uploaded successfully.");
            } else {
                // 文件上传失败处理
                System.out.println("Failed to upload the file. ResponseCode: " + responseCode);
            }
        } catch (Exception e) {
            e.printStackTrace();
        } finally {
            if (connection != null) {
                connection.disconnect();
            }
        }
    }

    public static void main(String[] args) {
        String preSignedUrlOrHttpUrl = "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param中Url字段的值";
        // 将本地文件上传至临时存储
        String filePath = "请替换为您需要上传文件的实际本地路径（以Linux为例：/xxx/xxx/阿里云百炼系列手机产品介绍.docx）";
        uploadFile(preSignedUrlOrHttpUrl, filePath);
    }
}
```

<a id="fig-code-group-php-tab"></a>

PHP

<a id="code-code-group-php"></a>

```php
<?php

/**
 * 将本地文件上传至临时存储
 *
 * @param string $preSignedUrl 从 ApplyFileUploadLease 接口获取的预签名 URL 或 HTTP 地址
 * @param array $headers 包含 "X-bailian-extra" 和 "Content-Type" 的请求头数组
 * @param string $filePath 本地文件路径
 * @throws Exception 如果上传失败
 */
function uploadFile($preSignedUrl, $headers, $filePath) {
    // 读取文件内容
    $fileContent = file_get_contents($filePath);
    if ($fileContent === false) {
        throw new Exception("无法读取文件: " . $filePath);
    }

    // 初始化 cURL 会话
    $ch = curl_init();

    // 设置 cURL 选项
    curl_setopt($ch, CURLOPT_URL, $preSignedUrl);
    curl_setopt($ch, CURLOPT_CUSTOMREQUEST, "PUT"); // 使用 PUT 方法
    curl_setopt($ch, CURLOPT_POSTFIELDS, $fileContent); // 设置请求体为文件内容
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true); // 返回响应结果而不是直接输出

    // 构建请求头
    $uploadHeaders = [
        "X-bailian-extra: " . $headers["X-bailian-extra"],
        "Content-Type: " . $headers["Content-Type"]
    ];
    curl_setopt($ch, CURLOPT_HTTPHEADER, $uploadHeaders);

    // 执行请求
    $response = curl_exec($ch);

    // 获取 HTTP 响应码
    $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);

    // 关闭 cURL 会话
    curl_close($ch);

    // 检查响应码
    if ($httpCode != 200) {
        throw new Exception("上传失败，HTTP 状态码: " . $httpCode . "，错误信息: " . $response);
    }

    // 上传成功
    echo "File uploaded successfully.\n";
}

/**
 * 主函数：本地文件上传
 */
function main() {
    // 请替换为您在上一步中调用 ApplyFileUploadLease 接口实际返回的 Data.Param 中 Url 字段的值
    $preSignedUrl = "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param中Url字段的值";

    // 请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中的 X-bailian-extra 和 Content-Type
    $headers = [
        "X-bailian-extra" => "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中X-bailian-extra字段的值",
        "Content-Type" => "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中Content-Type字段的值（返回空值时，传空值即可）"
    ];

    // 将本地文件上传至临时存储
    $filePath = "请替换为您需要上传文件的实际本地路径（以Linux为例：/xxx/xxx/阿里云百炼系列手机产品介绍.docx）";

    try {
        uploadFile($preSignedUrl, $headers, $filePath);
    } catch (Exception $e) {
        echo "Error: " . $e->getMessage() . "\n";
    }
}

// 调用主函数
main();

?>
```

<a id="fig-code-group-node-js-tab"></a>

Node.js

<a id="code-code-group-node-js"></a>

```javascript
const fs = require('fs');
const axios = require('axios');

/**
 * 将本地文件上传至临时存储
 *
 * @param {string} preSignedUrl - 上传租约中的URL
 * @param {Object} headers - 上传请求的头部
 * @param {string} filePath - 文件本地路径
 * @throws {Error} 如果上传失败
 */
async function uploadFile(preSignedUrl, headers, filePath) {
    // 构建上传所需的请求头
    const uploadHeaders = {
        "X-bailian-extra": headers["X-bailian-extra"],
        "Content-Type": headers["Content-Type"]
    };

    // 创建文件读取流
    const fileStream = fs.createReadStream(filePath);

    try {
        // 使用 axios 发送 PUT 请求
        const response = await axios.put(preSignedUrl, fileStream, {
            headers: uploadHeaders
        });

        // 检查响应状态码
        if (response.status === 200) {
            console.log("File uploaded successfully.");
        } else {
            console.error(`Failed to upload the file. ResponseCode: ${response.status}`);
            throw new Error(`Upload failed with status code: ${response.status}`);
        }
    } catch (error) {
        // 处理错误
        console.error("Error during upload:", error.message);
        throw new Error(`上传失败: ${error.message}`);
    }
}

/**
 * 主函数：本地文件上传
 */
function main() {
    const preSignedUrl = "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param中Url字段的值";

    const headers = {
        "X-bailian-extra": "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中X-bailian-extra字段的值",
        "Content-Type": "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中Content-Type字段的值（返回空值时，传空值即可）"
    };

    // 将本地文件上传至临时存储
    const filePath = "请替换为您需要上传文件的实际本地路径（以Linux为例：/xxx/xxx/阿里云百炼系列手机产品介绍.docx）";

    uploadFile(preSignedUrl, headers, filePath)
        .then(() => {
            console.log("Upload completed.");
        })
        .catch((err) => {
            console.error("Upload failed:", err.message);
        });
}

// 调用主函数
main();
```

<a id="fig-code-group-c-tab"></a>

C#

<a id="code-code-group-c"></a>

```csharp
using System;
using System.IO;
using System.Net;

public class UploadFileExample
{
    public static void UploadFile(string preSignedUrl, string filePath)
    {
        HttpWebRequest connection = null;
        try
        {
            // 创建 URL 对象
            Uri url = new Uri(preSignedUrl);
            connection = (HttpWebRequest)WebRequest.Create(url);
            // 设置请求方法用于文件上传，需与您在上一步中调用 ApplyFileUploadLease 接口实际返回的 Data.Param 中 Method 字段的值一致
            connection.Method = "PUT";
            // 允许向 connection 输出，因为这个连接是用于上传文件的
            connection.AllowWriteStreamBuffering = false;
            connection.SendChunked = false;
            // 设置请求头，需与您在上一步中调用 ApplyFileUploadLease 接口实际返回的 Data.Param.Headers 中的字段值一致
            connection.Headers["X-bailian-extra"] = "请替换为您在上一步中调用 ApplyFileUploadLease 接口实际返回的 Data.Param.Headers 中 X-bailian-extra 字段的值";
            connection.ContentType = "请替换为您在上一步中调用 ApplyFileUploadLease 接口实际返回的 Data.Param.Headers 中 Content-Type 字段的值（返回空值时，传空值即可）";
            // 读取文件并通过连接上传
            using (var fileStream = new FileStream(filePath, FileMode.Open, FileAccess.Read))
            using (var requestStream = connection.GetRequestStream())
            {
                byte[] buffer = new byte[4096];
                int bytesRead;
                while ((bytesRead = fileStream.Read(buffer, 0, buffer.Length)) != 0)
                {
                    requestStream.Write(buffer, 0, bytesRead);
                }
                requestStream.Flush();
            }
            // 检查响应
            using (HttpWebResponse response = (HttpWebResponse)connection.GetResponse())
            {
                if (response.StatusCode == HttpStatusCode.OK)
                {
                    // 文件上传成功处理
                    Console.WriteLine("File uploaded successfully.");
                }
                else
                {
                    // 文件上传失败处理
                    Console.WriteLine($"Failed to upload the file. ResponseCode: {response.StatusCode}");
                }
            }
        }
        catch (Exception e)
        {
            Console.WriteLine(e.Message);
            e.StackTrace.ToString();
        }
        finally
        {
            if (connection != null)
            {
                connection.Abort();
            }
        }
    }

    public static void Main(string[] args)
    {
        string preSignedUrlOrHttpUrl = "请替换为您在上一步中调用 ApplyFileUploadLease 接口实际返回的 Data.Param 中 Url 字段的值";
        // 将本地文件上传至临时存储
        string filePath = "请替换为您需要上传文件的实际本地路径（以Linux为例：/xxx/xxx/阿里云百炼系列手机产品介绍.docx）";
        UploadFile(preSignedUrlOrHttpUrl, filePath);
    }
}
```

<a id="fig-code-group-go-tab"></a>

Go

<a id="code-code-group-go"></a>

```go
package main

import (
    "fmt"
    "io"
    "os"

    "github.com/go-resty/resty/v2"
)

// UploadFile 将本地文件上传至临时存储。
//
// 参数:
//   - preSignedUrl (string): 上传租约中的 URL。
//   - headers (map[string]string): 上传请求的头部。
//   - filePath (string): 文件本地路径。
//
// 返回:
//   - error: 如果上传失败返回错误信息，否则返回 nil
func UploadFile(preSignedUrl string, headers map[string]string, filePath string) error {
    // 打开本地文件
    file, err := os.Open(filePath)
    if err != nil {
        return fmt.Errorf("打开文件失败: %w", err)
    }
    defer file.Close()

    // 读取内容
    body, err := io.ReadAll(file)
    if err != nil {
        return fmt.Errorf("读取文件失败: %w", err)
    }

    // 创建 REST 客户端
    client := resty.New()

    // 构建上传所需的请求头
    uploadHeaders := map[string]string{
        "X-bailian-extra": headers["X-bailian-extra"],
        "Content-Type":    headers["Content-Type"],
    }

    // 发送 PUT 请求
    resp, err := client.R().
        SetHeaders(uploadHeaders).
        SetBody(body).
        Put(preSignedUrl)

    if err != nil {
        return fmt.Errorf("发送请求失败: %w", err)
    }

    // 检查 HTTP 响应状态码
    if resp.IsError() {
        return fmt.Errorf("HTTP 错误: %d", resp.StatusCode())
    }

    fmt.Println("File uploaded successfully.")
    return nil
}

// main 主函数
func main() {
    // 请替换为您在上一步中调用 ApplyFileUploadLease 接口实际返回的 Data.Param 中 Url 字段的值
    preSignedUrl := "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param中Url字段的值"

    // 请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中的 X-bailian-extra 和 Content-Type
    headers := map[string]string{
        "X-bailian-extra": "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中X-bailian-extra字段的值",
        "Content-Type":    "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中Content-Type字段的值（返回空值时，传空值即可）",
    }

    // 将本地文件上传至临时存储
    filePath := "请替换为您需要上传文件的实际本地路径（以Linux为例：/xxx/xxx/阿里云百炼系列手机产品介绍.docx）"

    // 调用上传函数
    err := UploadFile(preSignedUrl, headers, filePath)
    if err != nil {
        fmt.Printf("上传失败: %v\n", err)
    }
}
```

<a id="url地址上传"></a>

<a id="url地址上传-h4"></a>

#### URL地址上传

> 请确保 URL 公开可访问且指向一个有效的文件。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-python-tab"></a>

Python

<a id="code-code-group-2-python"></a>

```python
import requests
from urllib.parse import urlparse

def upload_file_link(pre_signed_url, source_url_string):
    """
    将可通过公网访问的文件上传至临时存储。

    参数:
        pre_signed_url (str): 上传租约中的 URL。
        source_url_string (str): 文件的URL地址。

    返回:
        阿里云百炼服务的响应。
    """
    try:
        # 设置请求头
        headers = {
            "X-bailian-extra": "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中X-bailian-extra字段的值",
            "Content-Type": "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中Content-Type字段的值（返回空值时，传空值即可）"
        }

        # 设置访问文件URL地址的请求方法为GET
        source_response = requests.get(source_url_string)
        if source_response.status_code != 200:
            raise RuntimeError("Failed to get source file.")

        # 下方设置请求方法用于文件上传，需与您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param中Method字段的值一致
        response = requests.put(pre_signed_url, data=source_response.content, headers=headers)

        # 检查响应状态码
        if response.status_code == 200:
            print("File uploaded successfully.")
        else:
            print(f"Failed to upload the file. ResponseCode: {response.status_code}")

    except Exception as e:
        print(f"An error occurred: {str(e)}")

if __name__ == "__main__":

    pre_signed_url_or_http_url = "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param中Url字段的值（返回空值时，传空值即可）"

    # 文件的URL地址
    source_url = "请替换为您需要上传文件的URL地址"
    upload_file_link(pre_signed_url_or_http_url, source_url)
```

<a id="fig-code-group-2-java-tab"></a>

Java

<a id="code-code-group-2-java"></a>

```java
import java.io.BufferedInputStream;
import java.io.DataOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;

public class UploadFile {
    public static void uploadFileLink(String preSignedUrl, String sourceUrlString) {
        HttpURLConnection connection = null;
        try {
            // 创建URL对象
            URL url = new URL(preSignedUrl);
            connection = (HttpURLConnection) url.openConnection();
            // 设置请求方法用于文件上传，需与您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param中Method字段的值一致
            connection.setRequestMethod("PUT");
            // 允许向connection输出，因为这个连接是用于上传文件的
            connection.setDoOutput(true);
            connection.setRequestProperty("X-bailian-extra", "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中X-bailian-extra字段的值");
            connection.setRequestProperty("Content-Type", "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中Content-Type字段的值（返回空值时，传空值即可）");
            URL sourceUrl = new URL(sourceUrlString);
            HttpURLConnection sourceConnection = (HttpURLConnection) sourceUrl.openConnection();
            // 设置访问文件URL地址的请求方法为GET
            sourceConnection.setRequestMethod("GET");
            // 获取响应码，200表示请求成功
            int sourceFileResponseCode = sourceConnection.getResponseCode();
            // 从URL地址读取文件并通过连接上传
            if (sourceFileResponseCode != HttpURLConnection.HTTP_OK) {
                throw new RuntimeException("Failed to get source file.");
            }
            try (DataOutputStream outStream = new DataOutputStream(connection.getOutputStream());
                 InputStream in = new BufferedInputStream(sourceConnection.getInputStream())) {
                byte[] buffer = new byte[4096];
                int bytesRead;
                while ((bytesRead = in.read(buffer)) != -1) {
                    outStream.write(buffer, 0, bytesRead);
                }
                outStream.flush();
            }
            // 检查响应
            int responseCode = connection.getResponseCode();
            if (responseCode == HttpURLConnection.HTTP_OK) {
                // 文件上传成功
                System.out.println("File uploaded successfully.");
            } else {
                // 文件上传失败
                System.out.println("Failed to upload the file. ResponseCode: " + responseCode);
            }
        } catch (Exception e) {
            e.printStackTrace();
        } finally {
            if (connection != null) {
                connection.disconnect();
            }
        }
    }

    public static void main(String[] args) {
        String preSignedUrlOrHttpUrl = "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param中Url字段的值";

        String sourceUrl = "请替换为您需要上传文件的URL地址";
        uploadFileLink(preSignedUrlOrHttpUrl, sourceUrl);
    }
}
```

<a id="fig-code-group-2-php-tab"></a>

PHP

<a id="code-code-group-2-php"></a>

```php
<?php

/**
 * 将可通过公网访问的文件上传至临时存储
 *
 * @param string $preSignedUrl 从 ApplyFileUploadLease 接口获取的预签名 URL 或 HTTP 地址
 * @param array $headers 包含 "X-bailian-extra" 和 "Content-Type" 的请求头数组
 * @param string $sourceUrl 文件的URL地址
 * @throws Exception 如果上传失败
 */
function uploadFile($preSignedUrl, $headers, $sourceUrl) {

    $fileContent = file_get_contents($sourceUrl);
    if ($fileContent === false) {
        throw new Exception("无法从给定的URL地址下载文件: " . $sourceUrl);
    }
    // 初始化 cURL 会话
    $ch = curl_init();

    // 设置 cURL 选项
    curl_setopt($ch, CURLOPT_URL, $preSignedUrl);
    curl_setopt($ch, CURLOPT_CUSTOMREQUEST, "PUT"); // 使用 PUT 方法
    curl_setopt($ch, CURLOPT_POSTFIELDS, $fileContent); // 设置请求体为文件内容
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true); // 返回响应结果而不是直接输出

    // 构建请求头
    $uploadHeaders = [
        "X-bailian-extra: " . $headers["X-bailian-extra"],
        "Content-Type: " . $headers["Content-Type"]
    ];
    curl_setopt($ch, CURLOPT_HTTPHEADER, $uploadHeaders);

    // 执行请求
    $response = curl_exec($ch);

    // 获取 HTTP 响应码
    $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);

    // 关闭 cURL 会话
    curl_close($ch);

    // 检查响应码
    if ($httpCode != 200) {
        throw new Exception("上传失败，HTTP 状态码: " . $httpCode . "，错误信息: " . $response);
    }

    // 上传成功
    echo "File uploaded successfully.\n";
}

/**
 * 主函数：将可通过公网访问的文件上传至临时存储
 */
function main() {
    // 请替换为您在上一步中调用 ApplyFileUploadLease 接口实际返回的 Data.Param 中 Url 字段的值
    $preSignedUrl = "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param中Url字段的值";

    // 请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中的 X-bailian-extra 和 Content-Type
    $headers = [
        "X-bailian-extra" => "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中X-bailian-extra字段的值",
        "Content-Type" => "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中Content-Type字段的值（返回空值时，传空值即可）"
    ];

    $sourceUrl = "请替换为您需要上传文件的URL地址";

    try {
        uploadFile($preSignedUrl, $headers, $sourceUrl);
    } catch (Exception $e) {
        echo "Error: " . $e->getMessage() . "\n";
    }
}

// 调用主函数
main();

?>
```

<a id="fig-code-group-2-node-js-tab"></a>

Node.js

<a id="code-code-group-2-node-js"></a>

```javascript
const axios = require('axios');

/**
 * 将可通过公网访问的文件上传至临时存储
 *
 * @param {string} preSignedUrl - 上传租约中的URL
 * @param {Object} headers - 上传请求的头部
 * @param {string} sourceUrl - 文件的URL地址
 * @throws {Error} 如果上传失败
 */
async function uploadFileFromUrl(preSignedUrl, headers, sourceUrl) {
    // 构建上传所需的请求头
    const uploadHeaders = {
        "X-bailian-extra": headers["X-bailian-extra"],
        "Content-Type": headers["Content-Type"]
    };

    try {
        // 从给定的URL地址下载文件
        const response = await axios.get(sourceUrl, {
            responseType: 'stream'
        });

        // 使用 axios 发送 PUT 请求
        const uploadResponse = await axios.put(preSignedUrl, response.data, {
            headers: uploadHeaders
        });

        // 检查响应状态码
        if (uploadResponse.status === 200) {
            console.log("File uploaded successfully from URL.");
        } else {
            console.error(`Failed to upload the file. ResponseCode: ${uploadResponse.status}`);
            throw new Error(`Upload failed with status code: ${uploadResponse.status}`);
        }
    } catch (error) {
        // 处理错误
        console.error("Error during upload:", error.message);
        throw new Error(`上传失败: ${error.message}`);
    }
}

/**
 * 主函数：将一个可公开直接下载的文件上传到临时存储
 */
function main() {
    const preSignedUrl = "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param中Url字段的值";

    const headers = {
        "X-bailian-extra": "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中X-bailian-extra字段的值",
        "Content-Type": "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中Content-Type字段的值（返回空值时，传空值即可）"
    };

    const sourceUrl = "请替换为您需要上传文件的URL地址";

    uploadFileFromUrl(preSignedUrl, headers, sourceUrl)
        .then(() => {
            console.log("Upload completed.");
        })
        .catch((err) => {
            console.error("Upload failed:", err.message);
        });
}

// 调用主函数
main();
```

<a id="fig-code-group-2-c-tab"></a>

C#

<a id="code-code-group-2-c"></a>

```csharp
using System;
using System.IO;
using System.Net;
using System.Net.Http;
using System.Threading.Tasks;

public class UploadFileExample
{
    public static async Task UploadFileFromUrl(string preSignedUrl, string url)
    {
        try
        {
            // 创建 HTTP 客户端从给定的URL地址下载文件
            using (HttpClient httpClient = new HttpClient())
            {
                HttpResponseMessage response = await httpClient.GetAsync(url, HttpCompletionOption.ResponseHeadersRead);
                response.EnsureSuccessStatusCode();

                // 获取文件流
                using (Stream fileStream = await response.Content.ReadAsStreamAsync())
                {
                    // 创建 URL 对象
                    Uri urlObj = new Uri(preSignedUrl);
                    HttpWebRequest connection = (HttpWebRequest)WebRequest.Create(urlObj);

                    // 设置请求方法用于文件上传
                    connection.Method = "PUT";
                    connection.AllowWriteStreamBuffering = false;
                    connection.SendChunked = false;

                    // 设置请求头（请替换为实际值）
                    connection.Headers["X-bailian-extra"] = "请替换为您在上一步中调用 ApplyFileUploadLease 接口实际返回的 Data.Param.Headers 中 X-bailian-extra 字段的值";
                    connection.ContentType = "请替换为您在上一步中调用 ApplyFileUploadLease 接口实际返回的 Data.Param.Headers 中 Content-Type 字段的值（返回空值时，传空值即可）";

                    // 获取请求流并写入文件流
                    using (Stream requestStream = connection.GetRequestStream())
                    {
                        byte[] buffer = new byte[4096];
                        int bytesRead;
                        while ((bytesRead = await fileStream.ReadAsync(buffer, 0, buffer.Length)) > 0)
                        {
                            await requestStream.WriteAsync(buffer, 0, bytesRead);
                        }
                        await requestStream.FlushAsync();
                    }

                    // 检查响应
                    using (HttpWebResponse responseResult = (HttpWebResponse)connection.GetResponse())
                    {
                        if (responseResult.StatusCode == HttpStatusCode.OK)
                        {
                            Console.WriteLine("File uploaded successfully from URL.");
                        }
                        else
                        {
                            Console.WriteLine($"Failed to upload the file. ResponseCode: {responseResult.StatusCode}");
                        }
                    }
                }
            }
        }
        catch (Exception e)
        {
            Console.WriteLine(e.Message);
            Console.WriteLine(e.StackTrace);
        }
    }

    public static async Task Main(string[] args)
    {
        string preSignedUrlOrHttpUrl = "请替换为您在上一步中调用 ApplyFileUploadLease 接口实际返回的 Data.Param 中 Url 字段的值";
        string url = "请替换为您需要上传文件的URL地址";

        await UploadFileFromUrl(preSignedUrlOrHttpUrl, url);
    }
}
```

<a id="fig-code-group-2-go-tab"></a>

Go

<a id="code-code-group-2-go"></a>

```go
package main

import (
    "fmt"
    "net/http"

    "github.com/go-resty/resty/v2"
)

// UploadFileFromUrl 将可通过公网访问的文件上传至临时存储。
//
// 参数:
//   - preSignedUrl (string): 上传租约中的 URL。
//   - headers (map[string]string): 上传请求的头部。
//   - sourceUrl (string): 文件的URL地址。
//
// 返回:
//   - error: 如果上传失败返回错误信息，否则返回 nil
func UploadFileFromUrl(preSignedUrl string, headers map[string]string, sourceUrl string) error {
    // 从给定的URL地址下载文件
    resp, err := http.Get(sourceUrl)
    if err != nil {
        return fmt.Errorf("获取文件失败: %w", err)
    }
    defer resp.Body.Close()

    if resp.StatusCode != http.StatusOK {
        return fmt.Errorf("获取文件失败，状态码: %d", resp.StatusCode)
    }

    // 创建 REST 客户端
    client := resty.New()

    // 构建上传所需的请求头
    uploadHeaders := map[string]string{
        "X-bailian-extra": headers["X-bailian-extra"],
        "Content-Type":    headers["Content-Type"],
    }

    // 发送 PUT 请求
    response, err := client.R().
        SetHeaders(uploadHeaders).
        SetBody(resp.Body).
        Put(preSignedUrl)

    if err != nil {
        return fmt.Errorf("发送请求失败: %w", err)
    }

    // 检查 HTTP 响应状态码
    if response.IsError() {
        return fmt.Errorf("HTTP 错误: %d", response.StatusCode())
    }

    fmt.Println("File uploaded successfully from URL.")
    return nil
}

// main 主函数
func main() {
    // 请替换为您在上一步中调用 ApplyFileUploadLease 接口实际返回的 Data.Param 中 Url 字段的值
    preSignedUrl := "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param中Url字段的值"

    // 请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中的 X-bailian-extra 和 Content-Type
    headers := map[string]string{
        "X-bailian-extra": "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中X-bailian-extra字段的值",
        "Content-Type":    "请替换为您在上一步中调用ApplyFileUploadLease接口实际返回的Data.Param.Headers中Content-Type字段的值（返回空值时，传空值即可）",
    }

    sourceUrl := "请替换为您需要上传文件的URL地址"

    // 调用上传函数
    err := UploadFileFromUrl(preSignedUrl, headers, sourceUrl)
    if err != nil {
        fmt.Printf("上传失败: %v\n", err)
    }
}
```

<a id="3-添加文件到类目中"></a>

<a id="50a3954544lxk"></a>

### 3\. 添加文件到类目中

阿里云百炼使用类目管理您上传的文件。因此，接下来您需要调用[AddFile接口](api-bailian-2023-12-29-addfile-8c254b3500bc50bc.md)将已上传的文件添加到同一业务空间下的类目中。

-   **parser：**请传入`DASHSCOPE_DOCMIND`。
    
-   **lease\_id：**请传入[申请文件上传租约](#30d77d8d0a9n1)时接口返回的`Data.FileUploadLeaseId`。
    
-   **category\_id：**本示例中，请传入`default`。若您使用了自建类目上传，则需传入对应的`category_id`。
    
    > **重要**
    >
    > 请确保此处传入的`CategoryId`与[申请文件上传租约](#30d77d8d0a9n1)步骤中使用的`CategoryId`保持一致，否则会出现`Category is mismatched`错误。
    

完成添加后，阿里云百炼将返回该文件的`FileId`，并自动开始解析您的文件。同时`lease_id`（租约ID）随即失效，**请勿再使用相同的租约ID重复提交**。

> **重要**
>
> -   子账号调用本示例前需获取[API权限](../model-user-guide/security-and-compliance/permission-management-overview.md#4adcb2854f9rv)（AliyunBailianDataFullAccess策略）。
> -   本示例支持[在线调试](https://api.aliyun.com/api/bailian/2023-12-29/AddFile)及多语言[代码示例生成](https://api.aliyun.com/api/bailian/2023-12-29/AddFile?lang=JAVA&tab=DEMO)。

**`AddFile`** 见[创建知识库完整示例](sdk-create-a4857e0f5751242b.md#example-create)。

-   Python 函数 `add_file`，Go 函数 `AddFile`。
-   类的静态方法：Java、PHP、Node.js 使用 `addFile`，C# 使用 `AddFile`。

上传成功后，传入租约 ID、原类目 ID 和解析器。保存返回的 `Data.FileId`，用于查询解析状态和创建索引。

<a id="accordion-请求示例-2"></a>

请求示例

<a id="code-block-7"></a>

```json
{
  "CategoryId": "default",
  "LeaseId": "d92bd94fa9b54326a2547415e100c9e2.1742195250069",
  "Parser": "DASHSCOPE_DOCMIND",
  "WorkspaceId": "llm-xxxxxxxxxxxxxxxx"
}
```

<a id="accordion-响应示例-2"></a>

响应示例

<a id="code-block-8"></a>

```json
{
  "Status": "200",
  "Message": "",
  "RequestId": "5832A1F4-AF91-5242-8B75-35BDC9XXXXXX",
  "Data": {
    "FileId": "file_0b21e0a852cd40cd9741c54fefbb61cd_10xxxxxx",
    "Parser": "DASHSCOPE_DOCMIND"
  },
  "Code": "Success",
  "Success": "true"
}
```

<a id="4-查询文件的解析状态"></a>

<a id="42b2686d1d0jz"></a>

### 4\. 查询文件的解析状态

未解析完成的文件无法用于知识库，在请求高峰时段，该过程可能需要数小时。您可以调用[DescribeFile接口](api-bailian-2023-12-29-describefile-020886c28a208bf2.md)查询文件的解析状态。

-   **file\_id：**请传入[添加文件到类目中](#50a3954544lxk)时接口返回的`FileId`。

当本接口返回的`Data.Status`字段值为`PARSE_SUCCESS`时，表示文件已解析完成，可以将其导入知识库。

> **重要**
>
> -   子账号调用本示例前需获取[API权限](../model-user-guide/security-and-compliance/permission-management-overview.md#4adcb2854f9rv)（AliyunBailianDataFullAccess或AliyunBailianDataReadOnlyAccess策略）。
> -   本示例支持[在线调试](https://api.aliyun.com/api/bailian/2023-12-29/DescribeFile)及多语言[代码示例生成](https://api.aliyun.com/api/bailian/2023-12-29/DescribeFile?lang=JAVA&tab=DEMO)。

**`DescribeFile`** 见[创建知识库完整示例](sdk-create-a4857e0f5751242b.md#example-create)。

-   Python 函数 `describe_file`，Go 函数 `DescribeFile`。
-   类的静态方法：Java、PHP、Node.js 使用 `describeFile`，C# 使用 `DescribeFile`。

用业务空间 ID 和 `FileId` 查询 `Data.Status`。状态为 `PARSE_SUCCESS` 后，再用该文件创建知识库。

<a id="accordion-请求示例-3"></a>

请求示例

<a id="code-block-9"></a>

```json
{
  "FileId": "file_0b21e0a852cd40cd9741c54fefbb61cd_10xxxxxx",
  "WorkspaceId": "llm-xxxxxxxxxxxxxxxx"
}
```

<a id="accordion-响应示例-3"></a>

响应示例

<a id="code-block-10"></a>

```json
{
  "Status": "200",
  "Message": "",
  "RequestId": "B9246251-987A-5628-8E1E-17BB39XXXXXX",
  "Data": {
    "CategoryId": "cate_206ea350f0014ea4a324adff1ca13011_10xxxxxx",
    "Status": "PARSE_SUCCESS",
    "FileType": "docx",
    "CreateTime": "2025-03-17 15:47:13",
    "FileName": "阿里云百炼系列手机产品介绍.docx",
    "FileId": "file_0b21e0a852cd40cd9741c54fefbb61cd_10xxxxxx",
    "SizeInBytes": "14015",
    "Parser": "DASHSCOPE_DOCMIND"
  },
  "Code": "Success",
  "Success": true
}
```

当状态为 `PARSE_SUCCESS` 时，用 `FileId` [创建索引](sdk-create-a4857e0f5751242b.md#64381d8463c79)或[追加到已有知识库](sdk-update-09d63da4265050ed.md#f78d5993d3uig)。
