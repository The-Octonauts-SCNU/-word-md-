# Markdown 处理流程脚本说明

## 使用步骤

1. **从 DOCX 文件中提取图片**  
   使用 `docx_to_markdown.py`  
   - 将 `.docx` 文件中的图片提取出来  
   - 存放在 `media/media` 文件夹中  

2. **清理 Markdown 文件中的 HTML 字符**  
   使用 `markdown_cleaner.py`  
   - 删除 `.md` 文件中的 HTML 格式字符  

3. **修复代码块格式**  
   使用 `markdown_repair.py`  
   - 将 `.md` 文件的代码块修正为统一、规范的代码格式  

4. **修正标题格式**  
   使用 `markdown_setting.py`  
   - 逐个修复 `.md` 文件中的错误标题  

5. **分块处理 Markdown 文件**  
   使用 `markdown_split.py`  
   - 默认按照 **二级标题 (##)** 进行分块  

---

## 使用示例

```bash
python D:\python\markdown_improved\main.py E:\TestProgram\STM32_FreeRTOS学习.docx E:\TestProgram
