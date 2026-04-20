#!/usr/bin/env python3
"""
FABRIC知识图谱 - 分产品JSON文件生成器
从批量数据中提取每个产品的独立JSON文件
"""

import argparse
import json
from pathlib import Path


DEFAULT_WORKSPACE = Path(__file__).resolve().parent

def load_json_file(filepath):
    """加载JSON文件"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_json_file(filepath, data):
    """保存JSON文件"""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def extract_product_data(product_id, batch_data):
    """从批量数据中提取单个产品的数据"""
    # 查找产品
    product = None
    for p in batch_data['entities']['products']:
        if p['id'] == product_id:
            product = p
            break
    
    if not product:
        return None
    
    # 构建产品数据结构
    product_data = {
        "metadata": {
            "product_id": product_id,
            "product_name": product['name'],
            "source_files": [product['source_file']],
            "processing_date": batch_data['metadata']['processing_date'],
            "data_level": "Engineering Level" if "tolerances" in product.get("specifications", {}) else "Marketing Level"
        },
        "product": product,
        "related_entities": {
            "materials": [],
            "procedures": [],
            "departments": [],
            "companies": [],
            "standards": []
        },
        "relationships": {
            "manufactured_by": [],
            "used_in": [],
            "applicable_in": [],
            "contains_material": [],
            "complies_with": []
        },
        "engineering_data": {
            "tolerances": {},
            "sterilization": {},
            "packaging": {},
            "shelf_life": "",
            "certifications": {}
        }
    }
    
    # 提取相关材料
    for material in batch_data['entities'].get('materials', []):
        if product_id in material.get('used_in', []):
            product_data['related_entities']['materials'].append(material)
            product_data['relationships']['contains_material'].append({
                "from": product_id,
                "to": material['id'],
                "type": "contains_material"
            })
    
    # 提取相关流程
    for procedure in batch_data['entities'].get('procedures', []):
        if product_id in procedure.get('applicable_products', []):
            product_data['related_entities']['procedures'].append(procedure)
            product_data['relationships']['used_in'].append({
                "from": product_id,
                "to": procedure['id'],
                "type": "used_in"
            })
    
    # 提取相关部门
    for department in batch_data['entities'].get('departments', []):
        if product_id in department.get('applicable_products', []):
            product_data['related_entities']['departments'].append(department)
            product_data['relationships']['applicable_in'].append({
                "from": product_id,
                "to": department['id'],
                "type": "applicable_in"
            })
    
    # 提取相关公司
    for company in batch_data['entities'].get('companies', []):
        if product_id in company.get('products', []):
            product_data['related_entities']['companies'].append(company)
            product_data['relationships']['manufactured_by'].append({
                "from": product_id,
                "to": company['id'],
                "type": "manufactured_by"
            })
    
    # 提取标准信息
    if 'standard' in product:
        product_data['related_entities']['standards'].append({
            "id": f"standard_{product_id.split('_')[1]}",
            "name": product['standard'],
            "type": "Standard",
            "source_file": product['source_file']
        })
        product_data['relationships']['complies_with'].append({
            "from": product_id,
            "to": f"standard_{product_id.split('_')[1]}",
            "type": "complies_with"
        })
    
    return product_data

def add_engineering_data(product_data, detailed_info):
    """添加工程级数据"""
    if detailed_info:
        product_data['engineering_data'].update(detailed_info)
        has_meaningful_details = any([
            bool(detailed_info.get('tolerances')),
            bool(detailed_info.get('sterilization')),
            bool(detailed_info.get('packaging')),
            bool(detailed_info.get('shelf_life')),
        ])
        product_data['metadata']['data_level'] = "Engineering Level" if has_meaningful_details else "Marketing Level"
    
    return product_data

def main():
    parser = argparse.ArgumentParser(description="Generate per-product FABRIC JSON files from batch exports.")
    parser.add_argument("--workspace", type=Path, default=DEFAULT_WORKSPACE, help="Workspace root containing the processed directory.")
    args = parser.parse_args()

    workspace_dir = args.workspace.resolve()
    processed_dir = workspace_dir / "processed"

    if not processed_dir.exists():
        raise FileNotFoundError(f"未找到 processed 目录: {processed_dir}")
    
    # 加载批量数据
    batch1_data = load_json_file(processed_dir / "batch1_fabric_kg.json")
    batch2_data = load_json_file(processed_dir / "batch2_fabric_kg.json")
    
    # 产品详细工程数据（从详细说明书中提取）
    engineering_data = {
        "product_001": {
            "tolerances": {
                "截面宽度": "a(±0.5)mm",
                "截面高度": "b(±0.5)mm",
                "夹臂长度": "L(±1.0)mm",
                "夹臂厚度": "t(±0.2)mm",
                "夹臂角度": "α(±2°)度",
                "夹臂开口宽度": "W(±0.5)mm"
            },
            "sterilization": {
                "method": "环氧乙烷",
                "indicator": "灭菌指示标识"
            },
            "packaging": {
                "type": "吸塑盒+透析纸",
                "sterile": True,
                "single_use": True
            },
            "shelf_life": "3年",
            "certifications": {
                "international": "None",
                "domestic": "国械注准20243020412"
            }
        },
        "product_002": {
            "tolerances": {
                "环形刀直径": "13-36mm ±2.0mm",
                "缝合钉高度": "3.2/2.8mm ±0.2mm",
                "龟头罩外径": "17.5-42.0mm ±2.0mm",
                "工作长度": "110mm ±5.0mm"
            },
            "sterilization": {
                "method": "环氧乙烷",
                "indicator": "灭菌指示标识"
            },
            "packaging": {
                "type": "吸塑盒+透析纸",
                "sterile": True,
                "single_use": True
            },
            "shelf_life": "3年",
            "certifications": {
                "international": "None",
                "domestic": "None"
            }
        },
        "product_003": {
            "tolerances": {
                "闭合器外壳直径": "13±0.5mm",
                "穿引器针管直径": ["1.4±0.05mm", "1.6±0.05mm", "1.8±0.1mm", "2.1±0.1mm"],
                "穿引器针管长度": ["90±5mm", "100±5mm", "160±15mm"]
            },
            "sterilization": {
                "method": "环氧乙烷",
                "indicator": "灭菌指示标识"
            },
            "packaging": {
                "type": "吸塑盒+透析纸",
                "sterile": True,
                "single_use": True
            },
            "shelf_life": "3年",
            "certifications": {
                "international": "None",
                "domestic": "浙械注准20232021045"
            }
        },
        "product_004": {
            "tolerances": {
                "穿刺套管内径": "5.8-17.9mm +0.3-0",
                "穿刺锥外径": "5.7-17.7mm ±0.15mm",
                "穿刺套管长度": ["60±2.0mm", "100±2.0mm", "110±2.0mm", "160±2.0mm"]
            },
            "sterilization": {
                "method": "环氧乙烷",
                "indicator": "灭菌指示标识"
            },
            "packaging": {
                "type": "吸塑盒+透析纸",
                "sterile": True,
                "single_use": True
            },
            "shelf_life": "3年",
            "certifications": {
                "international": "None",
                "domestic": "None"
            }
        },
        "product_005": {
            "tolerances": {},
            "sterilization": {},
            "packaging": {},
            "shelf_life": "",
            "certifications": {
                "international": "None",
                "domestic": "None"
            }
        },
        "product_006": {
            "tolerances": {
                "B型取物袋长度": "265±10mm",
                "B型取物袋直径": "10.5±1mm"
            },
            "sterilization": {
                "method": "环氧乙烷",
                "indicator": "灭菌指示标识"
            },
            "packaging": {
                "type": "吸塑盒+透析纸",
                "sterile": True,
                "single_use": True
            },
            "shelf_life": "3年",
            "certifications": {
                "international": "None",
                "domestic": "None"
            }
        }
    }
    
    # 处理每个产品
    products_to_process = [
        ("product_001", batch1_data),
        ("product_002", batch1_data),
        ("product_003", batch1_data),
        ("product_004", batch2_data),
        ("product_005", batch2_data),
        ("product_006", batch2_data)
    ]
    
    for product_id, batch_data in products_to_process:
        print(f"处理产品: {product_id}")
        
        # 提取基础数据
        product_data = extract_product_data(product_id, batch_data)
        
        if product_data:
            # 添加工程数据
            if product_id in engineering_data:
                product_data = add_engineering_data(product_data, engineering_data[product_id])
            
            # 保存文件
            output_file = processed_dir / f"{product_id}.json"
            save_json_file(output_file, product_data)
            print(f"  已保存: {output_file}")
        else:
            print(f"  警告: 未找到产品 {product_id}")
    
    print("\n所有产品JSON文件已生成完成！")

if __name__ == "__main__":
    main()
