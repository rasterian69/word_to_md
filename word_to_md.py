#!/usr/bin/env python3
import os
import subprocess
from datetime import datetime
from pathlib import Path
import shutil
import re

def clear_screen():
    """Clear the terminal screen."""
    os.system('clear')

def show_banner():
    """Display ASCII art banner."""
    print("""
╦ ╦┌─┐┬─┐┌┬┐  ┌┬┐┌─┐  ╔╦╗┌─┐┬─┐┬┌─┌┬┐┌─┐┬ ┬┌┐┌
║║║│ │├┬┘ ││   │ │ │  ║║║├─┤├┬┘├┴┐ │││ ││││││
╚╩╝└─┘┴└──┴┘   ┴ └─┘  ╩ ╩┴ ┴┴└─┴ ┴─┴┘└─┘└┴┘┘└┘
    """)

def check_pandoc():
    """Check if pandoc is installed."""
    try:
        result = subprocess.run(['pandoc', '--version'], 
                              capture_output=True, 
                              text=True, 
                              timeout=5)
        if result.returncode == 0:
            version = result.stdout.split('\n')[0]
            return True, version
        return False, None
    except FileNotFoundError:
        return False, None
    except Exception as e:
        return False, str(e)

def open_file_picker():
    """Open macOS file picker to select .docx files."""
    try:
        script = """
        tell application "System Events"
            activate
            set selectedFiles to (choose file with multiple selections allowed)
            set result to ""
            repeat with aFile in selectedFiles
                set result to result & POSIX path of aFile & linefeed
            end repeat
            return result
        end tell
        """
        
        result = subprocess.run(['osascript', '-e', script],
                              capture_output=True,
                              text=True,
                              timeout=30)
        
        if result.returncode == 0 and result.stdout.strip():
            files = [f.strip() for f in result.stdout.strip().split('\n') if f.strip()]
            # Filter for .docx files only
            docx_files = [f for f in files if f.lower().endswith('.docx')]
            return docx_files
        return []
    except Exception as e:
        print(f"❌ Error opening file picker: {e}")
        return []

def open_folder_picker():
    """Open macOS folder picker to select output directory."""
    try:
        script = """
        tell application "System Events"
            activate
            set selectedFolder to (choose folder)
            return POSIX path of selectedFolder
        end tell
        """
        
        result = subprocess.run(['osascript', '-e', script],
                              capture_output=True,
                              text=True,
                              timeout=30)
        
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
        return None
    except Exception as e:
        print(f"❌ Error opening folder picker: {e}")
        return None

def rename_images_in_directory(output_dir, base_filename):
    """
    Rename extracted images to follow naming convention: filename_img_001.ext
    Images stay in the same directory as the markdown file.
    """
    image_mapping = {}
    counter = 1
    
    # Supported image extensions
    image_extensions = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.svg'}
    
    # Check for media subdirectory created by pandoc
    media_dir = os.path.join(output_dir, 'media')
    
    if os.path.exists(media_dir):
        for filename in os.listdir(media_dir):
            file_path = os.path.join(media_dir, filename)
            
            if os.path.isfile(file_path):
                _, ext = os.path.splitext(filename)
                
                if ext.lower() in image_extensions:
                    new_name = f"{base_filename}_img_{counter:03d}{ext}"
                    new_path = os.path.join(output_dir, new_name)
                    
                    try:
                        shutil.move(file_path, new_path)
                        image_mapping[filename] = new_name
                        counter += 1
                    except Exception as e:
                        print(f"⚠️  Warning: Could not move image {filename}: {e}")
        
        # Remove empty media directory
        try:
            if os.path.exists(media_dir) and not os.listdir(media_dir):
                os.rmdir(media_dir)
        except Exception as e:
            print(f"⚠️  Warning: Could not remove media directory: {e}")
    
    return image_mapping

def update_markdown_image_refs(md_path, image_mapping):
    """Update markdown file to reference renamed images in same directory."""
    if not image_mapping:
        return
    
    try:
        with open(md_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Update image references in markdown
        for old_name, new_name in image_mapping.items():
            # Handle various markdown image reference patterns
            patterns = [
                f"![](media/{old_name})",
                f"![{old_name}](media/{old_name})",
                f"![](./media/{old_name})",
                f"![]({old_name})"
            ]
            
            # New reference is just the filename (same directory)
            new_ref = f"![{new_name}]({new_name})"
            
            for pattern in patterns:
                content = content.replace(pattern, new_ref)
        
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(content)
    except Exception as e:
        print(f"⚠️  Warning: Could not update image references: {e}")

def convert_docx_to_md(docx_path, output_dir):
    """Convert a single .docx file to .md using pandoc."""
    filename = os.path.basename(docx_path)
    base_filename = filename[:-5]  # Remove .docx
    
    # Create output directory if it doesn't exist
    try:
        os.makedirs(output_dir, exist_ok=True)
    except Exception as e:
        return False, None, f"Failed to create output directory: {e}"
    
    # Generate output file path
    md_filename = f"{base_filename}.md"
    md_path = os.path.join(output_dir, md_filename)
    
    # Check if .md file already exists
    if os.path.exists(md_path):
        # Create timestamped version
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        md_filename = f"{base_filename}_{timestamp}.md"
        md_path = os.path.join(output_dir, md_filename)
        base_filename = f"{base_filename}_{timestamp}"
    
    try:
        # Run pandoc conversion with media extraction
        result = subprocess.run([
            'pandoc',
            docx_path,
            '-f', 'docx',
            '-t', 'markdown',
            '-o', md_path,
            '--wrap=none',
            f'--extract-media={output_dir}'
        ], capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            # Move images from media subdirectory to same directory as .md
            image_mapping = rename_images_in_directory(output_dir, base_filename)
            
            # Update markdown references to point to renamed images
            update_markdown_image_refs(md_path, image_mapping)
            
            return True, md_path, None
        else:
            return False, None, result.stderr
            
    except subprocess.TimeoutExpired:
        return False, None, "Conversion timed out (>60 seconds)"
    except Exception as e:
        return False, None, str(e)

def main():
    """Main conversion process."""
    clear_screen()
    show_banner()
    
    print("\n=== Word to Markdown Converter ===\n")
    
    # Check if pandoc is installed
    print("Checking for pandoc...")
    pandoc_installed, version_info = check_pandoc()
    
    if not pandoc_installed:
        error_msg = "Pandoc is not installed. Please install it using: brew install pandoc"
        print(f"❌ {error_msg}")
        return
    
    print(f"✓ Found: {version_info}\n")
    print("-" * 60)
    
    # Open file picker to select .docx files
    print("\nOpening file picker...")
    print("Please select one or more .docx files to convert.\n")
    
    docx_files = open_file_picker()
    
    if not docx_files:
        print("❌ No files selected.")
        return
    
    print(f"\nSelected {len(docx_files)} file(s):")
    for file in docx_files:
        print(f"  • {os.path.basename(file)}")
    
    print("\n" + "-" * 60)
    
    # Ask user where to save files
    print("\nWhere would you like to save the converted files?")
    print("1. Same location as source files")
    print("2. Different location")
    
    choice = input("\nEnter choice (1 or 2): ").strip()
    
    if choice == "2":
        print("\nOpening folder picker...")
        output_dir = open_folder_picker()
        
        if not output_dir:
            print("❌ No output directory selected.")
            return
    else:
        # Use source directory for each file
        output_dir = None
    
    # Confirm before proceeding
    print("\n" + "-" * 60)
    proceed = input("\nProceed with conversion? (y/n): ").strip().lower()
    if proceed != 'y':
        print("❌ Conversion cancelled.")
        return
    
    print("\nStarting conversion...")
    print("-" * 60)
    
    # Statistics
    successful = 0
    failed = 0
    
    # Process each file
    for idx, docx_path in enumerate(docx_files, 1):
        filename = os.path.basename(docx_path)
        base_filename = filename[:-5]
        
        # Determine output directory for this file
        if output_dir:
            file_output_dir = output_dir
        else:
            file_output_dir = os.path.dirname(docx_path)
        
        print(f"\n[{idx}/{len(docx_files)}] Converting: {filename}")
        
        success, md_path, error = convert_docx_to_md(docx_path, file_output_dir)
        
        if success:
            successful += 1
            print(f"  ✓ Created: {os.path.basename(md_path)}")
            print(f"  ✓ Location: {file_output_dir}")
        else:
            failed += 1
            print(f"  ✗ Failed: {error}")
    
    # Summary
    print("\n" + "=" * 60)
    print("CONVERSION SUMMARY")
    print("=" * 60)
    print(f"Total files processed: {len(docx_files)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print("=" * 60)

if __name__ == "__main__":
    main()