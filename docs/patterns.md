# Reverse Prompt Engineer - 模式匹配规则文档

## 目录

- [概述](#概述)
- [JSON 模式](#json-模式)
- [代码块模式](#代码块模式)
- [Markdown 模式](#markdown-模式)
- [列表模式](#列表模式)
- [问答模式](#问答模式)
- [表格模式](#表格模式)
- [模板提取](#模板提取)

## 概述

Reverse Prompt Engineer 使用正则表达式匹配常见的输出结构，以便推断最可能的 prompt。本文档详细说明每种模式的检测规则。

## JSON 模式

### 检测特征

1. **简单 JSON 对象**
   ```
   {"key": "value"}
   {"name": "Alice", "age": 30}
   ```

2. **JSON 数组**
   ```
   [1, 2, 3]
   ["a", "b", "c"]
   ```

3. **嵌套 JSON**
   ```
   {"user": {"name": "Alice", "details": {"age": 30}}}
   ```

4. **键值对模式**
   ```
   Output: {"status": "success", "data": {...}}
   Response contains key-value pairs
   ```

### 匹配规则

```python
# 简单 JSON 对象（无嵌套）
json_simple = r'^\s*\{[^{}]*\}\s*$'

# JSON 数组
json_array = r'^\s*\[.*\]\s*$'

# 复杂嵌套 JSON
json_nested = r'^\s*\{[\s\S]*\}\s*$'
```

### 推断结果

| 检测到的模式 | 推断的 prompt |
|--------------|---------------|
| 简单对象 | `Please output a valid JSON object` |
| 数组 | `Please output a JSON array` |
| 嵌套对象 | `Please output a nested JSON structure` |

## 代码块模式

### 检测特征

1. **Markdown 代码块**
   ```
    ```python
    print("hello")
    ```
    ```

2. **行内代码**
    ```
    Use `print()` function to output.
    ```

3. **Python 特征**
   ```
   import os
   from typing import List
   ```

4. **Java/C# 特征**
   ```
   public class MyClass {
       void myMethod() {}
   }
   ```

5. **HTML/XML 标签**
   ```
   <div>Content</div>
   <p>Hello World</p>
   ```

6. **缩进代码（Markdown）**
   ```
       print("hello")
       return True
   ```

### 匹配规则

```python
# 代码块标记
code_block = r'```(\w*)\s*([\s\S]*?)\s*```'

# 行内代码
inline_code = r'`[^`]+`'

# Python 特征
python_import = r'import\s+\w+'

# Java/C# 特征
java_class = r'\b(public|private|class|void)\b'
```

### 推断结果

| 检测到的模式 | 推断的 prompt |
|--------------|---------------|
| 代码块标记 | `Please write a {language} code block` |
| Python 特征 | `Please write Python code` |
| Java/C# 特征 | `Please write Java/C# code` |
| HTML/XML | `Please output HTML/XML` |
| 缩进代码 | `Please format your response as code` |

## Markdown 模式

### 检测特征

1. **标题**
   ```
   # Main Title
   ## Section
   ### Subsection
   ```

2. **列表**
   ```
   - Item 1
   * Item 2
   1. Numbered item
   ```

3. **链接**
   ```
   [Click here](https://example.com)
   ```

4. **图片**
   ```
   ![Alt text](image.png)
   ```

5. **表格**
   ```
   | Header 1 | Header 2 |
    |----------|----------|
    | Value 1  | Value 2  |
   ```

### 匹配规则

```python
# 标题
md_heading = r'^#{1,6}\s+'

# 列表
md_list = r'^[-*]\s+|\d+\.\s+'

# 链接
md_link = r'\[([^\]]*)\]\(([^)]*\)'

# 图片
md_image = r'!\[[^\]]*\]\([^)]*\)'

# 表格
md_table = r'\|\s*[-:]+\s*\|'
```

### 推断结果

| 检测到的特征 | 推断的 prompt |
|--------------|---------------|
| 标题 | `Please use Markdown headings` |
| 列表 | `Please format your response as a list` |
| 链接 | `Please include links in your response` |
| 图片 | `Please include images in your response` |
| 表格 | `Please format your response as a table` |

## 列表模式

### 检测特征

列表项通常以以下符号开头：
- 连字符：`- Item`
- 星号：`* Item`
- 数字加点：`1. Item`

### 匹配规则

```python
list_item = r'^[-*]\s+|\d+\.\s+'
```

### 检测逻辑

1. 分割输出为行
2. 统计以列表符号开头的行数
3. 如果列表行占比 > 50%，则认为是列表格式

### 推断结果

| 列表占比 | 推断的 prompt |
|----------|---------------|
| > 50% | `Please provide a bullet or numbered list` |
| ≤ 50% | Not detected (use other patterns) |

## 问答模式

### 检测特征

1. **Q/A 格式**
   ```
   Q: What is this?
   A: This is that.
   ```

2. **Question/Answer 格式**
   ```
   Question: How does it work?
   Answer: It works by...
   ```

### 匹配规则

```python
# Q/A 格式
qa_format = r'Q:\s*(.+?)\s*\n\s*A:\s*(.+)'

# Question 前缀
question_prefix = r'^(Question|Q)\s*:'
```

### 推断结果

| 检测到的格式 | 推断的 prompt |
|--------------|---------------|
| Q/A 格式 | `Please answer in Q&A format` |
| Question 前缀 | `Please provide question-answer responses` |

## 表格模式

### 检测特征

1. **Markdown 表格**
   ```
   | Header 1 | Header 2 |
    |----------|----------|
    | Value 1  | Value 2  |
   ```

2. **管道分隔表格**
   ```
   |col1|col2|
   |val1|val2|
   |val3|val4|
   ```

3. **制表符分隔**
   ```
   col1    col2
   val1    val2
   ```

### 匹配规则

```python
# Markdown 表格分隔符
table_delimiter = r'\|\s*[-:]+\s*\|'

# 管道分隔行
table_pipe = r'^\|.+\|$'
```

### 推断结果

| 检测到的格式 | 推断的 prompt |
|--------------|---------------|
| Markdown 表格 | `Please format as a markdown table` |
| 管道分隔 | `Please use pipe-delimited format` |
| 制表符分隔 | `Please use tab-separated format` |

## 模板提取

### 功能说明

从输出中提取可替换的模板片段，用于生成新的示例。

### 使用方法

```python
from src.core.patterns import OutputPattern

pattern = OutputPattern()
fragments = pattern.extract_template_fragments("{'name': 'Alice'}")

for fragment in fragments:
    print(f"Type: {fragment['type']}")
    print(f"Template: {fragment['template']}")
    print(f"Placeholder: {fragment['placeholder']}")
```

### 输出格式

| 字段 | 说明 |
|------|------|
| `type` | 片段类型（json, code, markdown, list） |
| `content` | 原始内容 |
| `template` | 可替换的模板形式 |
| `placeholder` | 占位符名称 |

### 示例

#### JSON 模板提取

输入：
```python
"{'name': 'Alice', 'age': 30}"
```

输出：
```json
{
    "type": "json",
    "content": "{'name': 'Alice', 'age': 30}",
    "template": "{\n  \"name\": \"{name_value}\"\n}",
    "placeholder": "{json_content}"
}
```

#### 代码模板提取

输入：
```python
"```python\nprint('hello')\n```"
```

输出：
```json
{
    "type": "code",
    "content": "print('hello')",
    "template": "```{language}\n{code_content}\n```",
    "placeholder": "{code_block}"
}
```
