import os
import sys
import math
import hashlib
from datetime import datetime

class FileSplitter:
    def __init__(self):
        """初始化分割器"""
        self.part_ext = '.part'
        self.info_ext = '.info'
    
    def split_file(self, file_path, max_size_mb=3.5, output_dir=None):
        """
        分割文件
        
        参数:
            file_path: 要分割的文件路径
            max_size_mb: 每个分割文件的最大大小（MB）
            output_dir: 输出目录（可选，默认为文件所在目录）
        
        返回:
            list: 分割后的文件列表
        """
        # 检查文件是否存在
        if not os.path.exists(file_path):
            print(f"❌ 错误: 文件 '{file_path}' 不存在")
            return None
        
        # 验证分割大小
        if max_size_mb <= 0:
            print("❌ 错误: 分割大小必须大于0MB")
            return None
        
        # 获取绝对路径
        file_path = os.path.abspath(file_path)
        
        # 获取文件大小
        file_size = os.path.getsize(file_path)
        max_size_bytes = int(max_size_mb * 1024 * 1024)
        
        print(f"📄 文件: {os.path.basename(file_path)}")
        print(f"📊 文件大小: {self._format_size(file_size)}")
        print(f"🔪 分割大小: {max_size_mb} MB ({self._format_size(max_size_bytes)})")
        
        # 计算需要分割成多少部分
        parts = math.ceil(file_size / max_size_bytes)
        print(f"📦 将分割为 {parts} 个部分")
        
        # 设置输出目录
        if output_dir is None:
            # 使用文件所在目录，如果为空则使用当前目录
            output_dir = os.path.dirname(file_path) or '.'
        else:
            # 确保输出目录是绝对路径
            output_dir = os.path.abspath(output_dir)
        
        # 确保输出目录存在
        if not os.path.exists(output_dir):
            try:
                os.makedirs(output_dir)
                print(f"📁 创建输出目录: {output_dir}")
            except Exception as e:
                print(f"❌ 创建目录失败: {e}")
                # 如果创建失败，使用当前目录
                output_dir = '.'
                print(f"📁 将使用当前目录: {output_dir}")
        
        # 获取文件名和扩展名
        base_name = os.path.basename(file_path)
        name_without_ext = os.path.splitext(base_name)[0]
        
        # 计算MD5校验和
        print("🔍 正在计算文件校验和...")
        md5_hash = self._calculate_md5(file_path)
        
        # 创建信息文件
        info_content = self._create_info_file(base_name, file_size, parts, max_size_mb, md5_hash)
        info_filename = f"{name_without_ext}{self.info_ext}"
        info_filepath = os.path.join(output_dir, info_filename)
        
        with open(info_filepath, 'w', encoding='utf-8') as f:
            f.write(info_content)
        
        print(f"📄 创建信息文件: {info_filename}")
        
        # 开始分割文件
        part_files = []
        print("🔄 开始分割文件...")
        
        try:
            with open(file_path, 'rb') as f:
                part_number = 1
                total_read = 0
                
                for i in range(parts):
                    # 计算本次读取的大小
                    bytes_left = file_size - total_read
                    read_size = min(max_size_bytes, bytes_left)
                    
                    # 读取数据
                    chunk = f.read(read_size)
                    if not chunk:
                        break
                    
                    # 创建部分文件名
                    part_filename = f"{name_without_ext}{self.part_ext}{part_number:03d}"
                    part_filepath = os.path.join(output_dir, part_filename)
                    
                    # 写入部分文件
                    with open(part_filepath, 'wb') as part_file:
                        part_file.write(chunk)
                    
                    total_read += len(chunk)
                    progress = (total_read / file_size) * 100
                    
                    # 显示进度条
                    bar_length = 30
                    filled_length = int(bar_length * progress // 100)
                    bar = '█' * filled_length + '░' * (bar_length - filled_length)
                    
                    print(f"📊 进度: [{bar}] {progress:.1f}% - "
                          f"部分 {part_number}/{parts}: {part_filename} "
                          f"({self._format_size(len(chunk))})")
                    
                    part_files.append(part_filepath)
                    part_number += 1
            
            print("✅ 分割完成！")
            print(f"📁 输出目录: {output_dir}")
            print(f"📦 文件列表:")
            for i, part_file in enumerate(part_files, 1):
                size = os.path.getsize(part_file)
                print(f"  {i:2d}. {os.path.basename(part_file)} ({self._format_size(size)})")
            
            return part_files
            
        except Exception as e:
            print(f"❌ 分割过程中发生错误: {e}")
            # 删除已创建的部分文件
            for part_file in part_files:
                try:
                    os.remove(part_file)
                except:
                    pass
            try:
                os.remove(info_filepath)
            except:
                pass
            return None
    
    def _calculate_md5(self, file_path):
        """计算文件的MD5校验和"""
        hash_md5 = hashlib.md5()
        try:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except:
            return "计算失败"
    
    def _create_info_file(self, filename, file_size, parts, max_size_mb, md5_hash):
        """创建信息文件内容"""
        info = f"""文件分割信息
===============
原文件名: {filename}
文件大小: {file_size} 字节 ({self._format_size(file_size)})
总部分数: {parts}
分割大小: {max_size_mb} MB
MD5校验和: {md5_hash}
创建时间: {self._get_current_time()}

部分文件列表:
"""
        
        base_name = os.path.splitext(filename)[0]
        for i in range(1, parts + 1):
            info += f"{base_name}{self.part_ext}{i:03d}\n"
        
        info += f"\n说明: 此信息文件用于记录分割详情。"
        info += f"\n每个部分文件最大不超过 {max_size_mb} MB。"
        
        return info
    
    def _format_size(self, size_bytes):
        """格式化文件大小显示"""
        if size_bytes >= 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"
        elif size_bytes >= 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.2f} MB"
        elif size_bytes >= 1024:
            return f"{size_bytes / 1024:.2f} KB"
        else:
            return f"{size_bytes} 字节"
    
    def _get_current_time(self):
        """获取当前时间"""
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def show_help():
    """显示帮助信息"""
    print("📁 文件分割工具 v3.0")
    print("=" * 60)
    print("功能: 将大文件分割为自定义大小的小文件")
    print()
    print("使用方法:")
    print("  命令行模式:")
    print("    python file_splitter.py <文件路径> [分割大小MB] [输出目录]")
    print()
    print("  交互模式:")
    print("    python file_splitter.py")
    print()
    print("示例:")
    print("  python file_splitter.py bigfile.zip 5           # 分割成5MB的文件")
    print("  python file_splitter.py video.mp4 10 ./output   # 分割成10MB的文件到output目录")
    print("  python file_splitter.py data.bin 1.5            # 分割成1.5MB的文件")
    print()
    print("注意: 分割大小可以是小数，如 0.5, 1.5, 2.75 等")


def interactive_mode():
    """交互式模式"""
    splitter = FileSplitter()
    
    print("📁 文件分割工具 - 交互模式")
    print("=" * 60)
    
    while True:
        print("\n请选择操作:")
        print("1. 🗂️  分割文件")
        print("2. ❓ 查看帮助")
        print("3. 🚪 退出")
        
        try:
            choice = input("\n请输入选择 (1-3): ").strip()
            
            if choice == "1":
                print("\n" + "=" * 40)
                
                # 获取文件路径
                file_path = input("请输入要分割的文件路径: ").strip()
                if not file_path:
                    print("❌ 文件路径不能为空")
                    continue
                
                if not os.path.exists(file_path):
                    print(f"❌ 错误: 文件 '{file_path}' 不存在")
                    continue
                
                # 获取分割大小
                while True:
                    size_input = input("请输入每个部分的最大大小 (MB，默认3.5): ").strip()
                    if not size_input:
                        max_size_mb = 3.5
                        break
                    
                    try:
                        max_size_mb = float(size_input)
                        if max_size_mb <= 0:
                            print("❌ 分割大小必须大于0")
                            continue
                        break
                    except ValueError:
                        print("❌ 请输入有效的数字")
                
                # 获取输出目录
                output_dir = input("请输入输出目录 (直接回车使用文件所在目录): ").strip()
                if not output_dir:
                    output_dir = None
                
                print("\n" + "=" * 40)
                splitter.split_file(file_path, max_size_mb, output_dir)
                
            elif choice == "2":
                show_help()
                
            elif choice == "3":
                print("\n感谢使用，再见！👋")
                break
            
            else:
                print("❌ 无效选择，请重新输入！")
                
        except KeyboardInterrupt:
            print("\n\n操作已取消")
            break
        except Exception as e:
            print(f"\n❌ 发生错误: {e}")


def main():
    """主函数 - 命令行模式"""
    try:
        # 如果没有参数，进入交互模式
        if len(sys.argv) == 1:
            interactive_mode()
            return
        
        # 解析参数
        if len(sys.argv) < 2:
            print("❌ 错误: 请指定要分割的文件路径")
            print()
            show_help()
            return
        
        file_path = sys.argv[1]
        
        # 处理分割大小参数
        max_size_mb = 3.5  # 默认值
        if len(sys.argv) >= 3:
            try:
                max_size_mb = float(sys.argv[2])
                if max_size_mb <= 0:
                    print("❌ 错误: 分割大小必须大于0MB")
                    return
            except ValueError:
                print("❌ 错误: 分割大小必须是数字")
                return
        
        # 处理输出目录参数
        output_dir = None
        if len(sys.argv) >= 4:
            output_dir = sys.argv[3]
        
        # 执行分割
        splitter = FileSplitter()
        splitter.split_file(file_path, max_size_mb, output_dir)
        
    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
    except Exception as e:
        print(f"\n❌ 程序发生错误: {e}")
        print("请确保文件路径正确且有足够的磁盘空间")


if __name__ == "__main__":
    main()