import os
import io
import time
import json
import base64
import tempfile
from datetime import datetime

import pandas as pd
import openpyxl
from docx import Document
from PIL import Image
import markdown
from bs4 import BeautifulSoup

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import JSONResponse, FileResponse
import shutil



from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from fastapi import APIRouter

# ==========================================
# 🚀 初始化与全局配置
# ==========================================
app = FastAPI(title="A23 智能处理引擎 API (终极重构版)")
DEFAULT_OUTPUT_DIR = os.getenv("OUTPUT_DIR", "temp_outputs")
os.makedirs(DEFAULT_OUTPUT_DIR, exist_ok=True)
KNOWLEDGE_FILE_PATH = "save_knowledge.json"
TEMPLATE_CONFIG_FILE = "template_registry.json"
TEMPLATE_DIR = "templates"
# 去掉了多个健康检查接口，合并了同类型的提取处理，简化了接口内代码


# ==========================================
# 🛠️ [模块 1] 核心工具：表头提取
# ==========================================
def get_headers_from_excel(file_obj):
    """提取 Excel 表头 (利用 pandas 极速读取首行)"""
    file_obj.seek(0)
    df = pd.read_excel(file_obj, nrows=0)
    return [str(c).strip() for c in df.columns.tolist() if str(c).strip() and "Unnamed" not in str(c)]

def get_headers_from_docx(file_obj):
    """提取 Word 表头 (寻找第一个非空表格)"""
    file_obj.seek(0)
    doc = Document(file_obj)
    for table in doc.tables:
        if not table.rows: continue
        headers = [cell.text.strip() for cell in table.rows[0].cells]
        headers = [h for h in headers if h]
        if headers: return headers
    return []

# ----没有保留：第一个sheet,解析不同类型提取表头（是否原本就重复？），如果没有就返回...？


# ==========================================
# 🛠️ [模块 2] 核心工具：文档内容解析 (提取文本、图片、表格)
# ==========================================
def extract_images_from_docx(doc):
    """提取 Word 中的内嵌图片，转为 Base64 供大模型读取"""
    images_base64 = []
    for rel in doc.part.rels.values():
        if "image" in rel.reltype:
            image_part = rel.target_part
            image_blob = image_part.blob
            try:
                img = Image.open(io.BytesIO(image_blob))
                fmt = img.format.lower()
            except:
                fmt = 'png'
            b64_str = base64.b64encode(image_blob).decode('utf-8')
            images_base64.append(f"data:image/{fmt};base64,{b64_str}")
    return images_base64

def extract_tables_from_docx(doc):
    """提取 Word 中的所有表格为二维数组"""
    tables_data = []
    for table in doc.tables:
        tables_data.append([[cell.text.strip() for cell in row.cells] for row in table.rows])
    return tables_data

def extract_text_from_docx(doc):
    """提取 Word 中的纯文本"""
    return "\n".join([para.text.strip() for para in doc.paragraphs if para.text.strip()])
# ------基本没有功能变化吧？---------------------


# ==========================================
# 🛠️ [模块 3] 核心工具：模板动态填充
# ==========================================
# 1. 通用请求模型 (契约)
class UniversalFillRequest(BaseModel):
    template_path: str = Field(..., description="模板文件的物理路径")
    extracted_data: List[Dict[str, Any]] = Field(..., description="大模型提取的结构化 JSON 数组")
    mapping: Optional[List[Dict[str, int]]] = Field(
        default=None, 
        description="针对 Word 多表的映射关系，例如 [{'desc_index': 0, 'json_index': 1}]"
    )
# 2. 通用 Excel 填表引擎 (表头映射法)
def universal_fill_excel(data_list: List[Dict[str, Any]], template_path: str, output_path: str):
    wb = openpyxl.load_workbook(template_path)
    ws = wb.active
    
    # 假设第一行是表头，建立 {表头名称: 列索引} 的映射
    header_map = {}
    for col_idx, cell in enumerate(ws[1], start=1):
        if cell.value:
            header_map[str(cell.value).strip()] = col_idx
            
    # 从第二行开始往下填
    current_row = ws.max_row + 1 if ws.max_row > 1 else 2
    
    for item in data_list:
        for key, value in item.items():
            # 如果大模型提取的 key 存在于表头中，则精准写入对应列
            if key in header_map:
                ws.cell(row=current_row, column=header_map[key], value=value)
        current_row += 1
        
    wb.save(output_path)
    wb.close()

# 3.通用 Word 填表引擎 (基于模糊匹配逻辑)
def universal_fill_word(data_list: List[Dict[str, Any]], template_path: str, output_path: str, mapping: List[Dict[str, int]] = None):
    doc = Document(template_path)
    
    def clean(text):
        return str(text).strip().replace("(", "（").replace(")", "）")

    def fill_single_table_multiple_rows(table, rows_data: List[Dict[str, Any]]):
        if len(table.rows) == 0 or not rows_data: 
            return
        
        header_cells = table.rows[0].cells
        cols_map = {clean(cell.text): i for i, cell in enumerate(header_cells)}
        
        for index, data in enumerate(rows_data):
            # 计算当前需要写入的实际物理行号（表头是第0行，数据从第1行开始）
            target_row_idx = index + 1 
            
            # 💡 核心修复：如果模板中已经存在这一行（预留的空白行），直接复用
            if target_row_idx < len(table.rows):
                target_row_cells = table.rows[target_row_idx].cells
            else:
                # 如果预留的行数不够用了，才动态在末尾新增行
                target_row_cells = table.add_row().cells

            for key, value in data.items():
                ckey = clean(key)
                for h_text, idx in cols_map.items():
                    if h_text in ckey or ckey in h_text:
                        target_row_cells[idx].text = "" if value is None else str(value)
                        break

    # [修复]: 调整调度逻辑
    if not mapping:
        # 默认模式：将所有大模型提取的数组(data_list)全部填入 Word 的第一个表格(tables[0])
        if doc.tables:
            fill_single_table_multiple_rows(doc.tables[0], data_list)
    else:
        # 如果你有复杂的多表映射逻辑 (比如 data_list[0:5] 去表1，[5:10]去表2)
        # 需要按照 desc_index 将数据先进行分组 (Group By)，然后再交给 fill_single_table_multiple_rows
        # 以下演示一种基础的多表一对一映射 (将包含多条数据的 data_list[j_idx] 填入 doc.tables[d_idx])
        for m in mapping:
            d_idx = m.get("desc_index")
            j_idx = m.get("json_index")
            if d_idx is not None and j_idx is not None and d_idx < len(doc.tables) and j_idx < len(data_list):
                # 注意：这里假设 data_list[j_idx] 本身就是一个 List[Dict]。如果是平铺的，需要先做数据切片。
                data_to_fill = data_list[j_idx] if isinstance(data_list[j_idx], list) else [data_list[j_idx]]
                fill_single_table_multiple_rows(doc.tables[d_idx], data_to_fill)

    doc.save(output_path)


# --------------从模块分区来看，感觉每个模块要做的事都做了，但是返回的一些提示好像没有了-------------


# =========================
# API 路由
# =========================

# ==========================================
# 🚪 [路由 1] 基础层：健康，知识库，存储模板文件库
# ==========================================
@app.get("/health")
async def health_check():
    """统一健康检查探针"""
    return {"status": "success", "message": "A23 API is running smoothly"}

@app.post("/save_knowledge")
async def save_knowledge(request: Request):
    """(Workflow 1 使用) 接收海量 JSON 并真正存入本地知识库文件"""
    try:
        data = await request.json()
        
        # 🔑 核心修复：把数据真正写入到硬盘上的 JSON 文件中
        with open(KNOWLEDGE_FILE_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            
        print(f"🎉 成功接收并【保存】 n8n 知识库数据，包大小: {len(str(data))} 字符")
        return {
            "success": True,
            "message": f"文档已解析并存入后端 {KNOWLEDGE_FILE_PATH}",
            "kb_id": f"kb_{int(time.time())}"
        }
    except Exception as e:
        return {"success": False, "message": f"后端处理失败: {str(e)}"}

@app.get("/get_knowledge")
async def get_knowledge():
    """(Workflow 2 使用) 读取知识库并作为标准 API 返回"""
    if not os.path.exists(KNOWLEDGE_FILE_PATH):
        return JSONResponse(content={"error": "知识库文件不存在"}, status_code=404)
    
    # 🔑 核心修正：由 Python 负责把文件拆开，直接返回里面的数据
    try:
        with open(KNOWLEDGE_FILE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data  # 直接返回解析好的数据字典或数组
    except Exception as e:
        return JSONResponse(content={"error": f"读取失败: {str(e)}"}, status_code=500)

@app.post("/register_template")
async def register_template(template: UploadFile = File(...)):
    """接收 n8n 发来的实体文件，存入物理硬盘，并记录路径"""
    try:
        os.makedirs(TEMPLATE_DIR, exist_ok=True)
        
        file_name = template.filename
        file_path = os.path.join(TEMPLATE_DIR, file_name)
        
        # 核心：把文件写入宿主机的物理硬盘！
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(template.file, buffer)
            
        # 把路径登记到 config 字典里
        config = {}
        if os.path.exists(TEMPLATE_CONFIG_FILE):
            with open(TEMPLATE_CONFIG_FILE, "r", encoding="utf-8") as f:
                config = json.load(f)
                
        config[file_name] = file_path
        
        with open(TEMPLATE_CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
            
        print(f"✅ 成功接收文件并保存至物理路径: {file_path}")
        return {"success": True, "message": "模板已落盘，路径已登记！", "path": file_path}
        
    except Exception as e:
        return {"success": False, "message": f"文件保存失败: {str(e)}"}
    
@app.get("/view_knowledge")
async def view_knowledge():
    """
    读取并返回当前硬盘中知识库的所有内容，方便调试和前端展示。
    """
    try:
        # 这里填入你实际的知识库文件路径变量，例如:
        target_file = KNOWLEDGE_FILE_PATH 
        
        # 1. 检查文件是否存在
        if not os.path.exists(target_file):
            return {
                "success": True, 
                "count": 0, 
                "data": [], 
                "message": "知识库当前为空（文件未创建）。"
            }
            
        # 2. 读取文件内容
        with open(target_file, "r", encoding="utf-8") as f:
            # 如果文件为空，捕捉 JSON 解码错误
            content = f.read().strip()
            if not content:
                data = []
            else:
                data = json.loads(content)
                
        # 3. 统计数据条数 (如果是数组就取长度，如果是字典算作 1 条)
        count = len(data) if isinstance(data, list) else 1 if data else 0
        
        return {
            "success": True, 
            "count": count,
            "data": data,
            "message": f"成功读取知识库，当前共有 {count} 条数据。"
        }
        
    except Exception as e:
        return {"success": False, "message": f"读取知识库失败: {str(e)}"}


# ==========================================
# 🚪 [路由 2] 提取层：(Workflow 2 使用) 获取表头
# ==========================================
@app.post("/extract_headers")
async def extract_headers_api(file: UploadFile = File(...)):
    """智能提取表头：自动识别 Excel/Word 后缀并分发"""
    try:
        content = await file.read()
        file_stream = io.BytesIO(content)
        ext = os.path.splitext(file.filename)[1].lower()

        if ext in [".xlsx", ".xls"]:
            headers = get_headers_from_excel(file_stream)
        elif ext == ".docx":
            headers = get_headers_from_docx(file_stream)
        else:
            raise HTTPException(status_code=400, detail=f"不支持的后缀名: {ext}")

        if not headers:
            raise HTTPException(status_code=400, detail="未能识别到有效表头")

        return {"status": "success", "headers_data": {"headers": headers, "file_name": file.filename}}
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "failed", "error": str(e)})

# ==========================================
# 🚪 [路由 3] 解析层：(Workflow 1 使用) 大一统全能解析接口
# ==========================================
@app.post("/parse_document")
async def api_parse_document(file: UploadFile = File(...)):
    """
    终极解析器：支持 .xlsx, .docx, .md
    n8n 不再需要做分支，直接把文件发到这里，后端自动判别解析。
    """
    ext = os.path.splitext(file.filename)[1].lower()
    contents = await file.read()
    
    try:
        # --- 分支 A：处理 Excel ---
        if ext in [".xlsx", ".xls"]:
            df = pd.read_excel(io.BytesIO(contents), engine='openpyxl').fillna("")
            return {"status": "success", "type": "excel", "data": df.to_dict(orient="records")}
            
        # --- 分支 B：处理 Word ---
        elif ext == ".docx":
            with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
                tmp.write(contents)
                tmp_path = tmp.name
            try:
                doc = Document(tmp_path)
                return {
                    "status": "success", "type": "word",
                    "text": extract_text_from_docx(doc),
                    "tables": extract_tables_from_docx(doc),
                    "images": extract_images_from_docx(doc)
                }
            finally:
                os.unlink(tmp_path)
                
        # --- 分支 C：处理 Markdown ---
        elif ext == ".md":
            # 兼容性解码
            text_str = contents.decode('utf-8') if b'\x00' not in contents else contents.decode('gbk', errors='ignore')
            html = markdown.markdown(text_str, extensions=['tables'])
            soup = BeautifulSoup(html, 'html.parser')
            
            tables = []
            for table in soup.find_all('table'):
                tables.append([[cell.get_text(strip=True) for cell in row.find_all(['th', 'td'])] for row in table.find_all('tr')])
                
            return {"status": "success", "type": "markdown", "text": soup.get_text(separator='\n', strip=True), "tables": tables}

        else:
            return {"status": "error", "message": f"不支持的文件格式: {ext}"}
            
    except Exception as e:
        return {"status": "error", "message": f"解析失败: {str(e)}"}
    

# ==========================================
# 🚪 [路由 4] 填充层：(Workflow 2 使用) 大一统模板填充返回接口
# ==========================================
@app.post("/fill_template")
async def api_fill_template(req: UniversalFillRequest):
    try:
        if not os.path.exists(req.template_path):
            return JSONResponse(status_code=404, content={"error": f"找不到模板文件: {req.template_path}"})

        file_name = os.path.basename(req.template_path)
        ext = os.path.splitext(file_name)[1].lower()
        output_filename = f"Result_{datetime.now().strftime('%Y%m%d_%H%M%S')}{ext}"
        output_path = os.path.join(DEFAULT_OUTPUT_DIR, output_filename)

        # 智能分发
        if ext in [".xlsx", ".xls"]:
            universal_fill_excel(req.extracted_data, req.template_path, output_path)
        elif ext == ".docx":
            universal_fill_word(req.extracted_data, req.template_path, output_path, req.mapping)
        else:
            return JSONResponse(status_code=400, content={"error": f"不支持填充此后缀: {ext}"})

        # 直接返回文件流！
        return FileResponse(
            path=output_path, 
            filename=output_filename,
            media_type='application/octet-stream'
        )
        
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": f"填表发生致命错误: {str(e)}"})
    
# ==========================================
# 路由5：一键清理知识库内的内容
# ==========================================
@app.post("/clear_knowledge")
async def clear_knowledge():
    """
    知识库清理器：一键清空本地知识库文件，为下一轮抽取重置状态。
    """
    try:
        # 这里填你实际的知识库文件路径变量，比如 KNOWLEDGE_FILE_PATH = "knowledge_base.json"
        target_file = KNOWLEDGE_FILE_PATH 
        
        if os.path.exists(target_file):
            # 最安全的做法：不要直接删文件，而是把它覆写为一个空的 JSON 数组或对象
            # 这样 get_knowledge 接口去读的时候才不会报错
            with open(target_file, "w", encoding="utf-8") as f:
                json.dump([], f) # 如果你存的是字典，就换成 {}
                
            print("🧹 知识库已被一键清空！")
            return {"success": True, "message": "知识库已彻底清空！"}
        else:
            return {"success": True, "message": "知识库本来就是空的，无需清理。"}
            
    except Exception as e:
        return {"success": False, "message": f"清空知识库失败: {str(e)}"}
    
    # ==========================================
# 路由6：一键清理模板、注册表与结果文件
# ==========================================
@app.post("/clear_templates")
async def clear_templates():
    """
    环境清理器：一键清空模板文件夹、重置注册表，并清空历史生成结果。
    """
    try:
        # 1. 清空 templates 文件夹
        if os.path.exists(TEMPLATE_DIR):
            for filename in os.listdir(TEMPLATE_DIR):
                file_path = os.path.join(TEMPLATE_DIR, filename)
                if os.path.isfile(file_path):
                    os.unlink(file_path)
                    
        # 2. 重置模板注册表 json
        with open(TEMPLATE_CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f)

        # 3. 清空临时生成的输出结果文件夹 temp_outputs
        if os.path.exists(DEFAULT_OUTPUT_DIR):
            for filename in os.listdir(DEFAULT_OUTPUT_DIR):
                file_path = os.path.join(DEFAULT_OUTPUT_DIR, filename)
                if os.path.isfile(file_path):
                    os.unlink(file_path)

        print("🧹 模板及历史文件已被一键清空！")
        return {"success": True, "message": "模板及历史生成文件已彻底清空！"}
        
    except Exception as e:
        return {"success": False, "message": f"清理失败: {str(e)}"}

# ------------------------------------------------------------


# ==========================================
# 🚀 启动器
# ==========================================
if __name__ == "__main__":
    import uvicorn
    print("🚀 A23 后端引擎 [极简重构版] 启动于 http://0.0.0.0:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)


