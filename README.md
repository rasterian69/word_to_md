# Word to Markdown Converter

A macOS utility that converts Microsoft Word (.docx) files to Markdown (.md) format with automatic image extraction and organization.

## Features

- ✨ **Batch Conversion**: Convert multiple .docx files at once
- 🖼️ **Image Extraction**: Automatically extracts images from Word documents
- 📁 **Smart Image Organization**: Renames and organizes extracted images with consistent naming
- 💾 **Flexible Output**: Save converted files to the same location as source or choose a custom directory
- ⚡ **Fast Processing**: Efficient conversion using Pandoc
- 🎨 **User-Friendly**: Interactive file and folder pickers with progress feedback

## Requirements

- **Python 3.6+**
- **macOS** (uses native file pickers via AppleScript)
- **Pandoc** - Document converter

## Installation

### 1. Install Pandoc

```bash
brew install pandoc
```

### 2. Verify Installation

```bash
pandoc --version
```

## Usage

### Running the Script

```bash
python3 word_to_md.py
```

### Workflow

1. **Select Files**: A file picker will open. Choose one or more .docx files to convert.
2. **Choose Output Location**: 
   - Option 1: Save in the same directory as source files
   - Option 2: Select a custom output directory
3. **Confirm & Convert**: Review your selections and proceed with conversion
4. **View Results**: Check the summary for successful/failed conversions

## Output

### Markdown Files
- Converted to standard Markdown format
- Preserves document structure, formatting, and content

### Images
- Extracted and saved in the same directory as the .md file
- Automatically renamed following pattern: `filename_img_001.ext`, `filename_img_002.ext`, etc.
- Image references in Markdown are automatically updated

## File Naming

If a .md file already exists at the output location, the new file is saved with a timestamp:
```
document.md          (first conversion)
document_20240115_143025.md  (if document.md exists)
```

## Troubleshooting

### Pandoc Not Found
```
Error: Pandoc is not installed
Solution: brew install pandoc
```

### File Picker Not Opening
- Ensure the script has proper permissions
- Try granting Terminal access in System Preferences > Security & Privacy

### Conversion Timeout
- The script has a 60-second timeout per file
- Large documents may take longer
- Check the error message for details

## Technical Details

- **Conversion Engine**: Pandoc (docx → markdown)
- **Image Handling**: Automatic extraction and relocation from media subdirectory
- **Encoding**: UTF-8
- **Markdown Flavor**: Pandoc-compatible Markdown

## Limitations

- macOS only (uses AppleScript for native file dialogs)
- Requires Pandoc installation
- Complex document formatting may not convert perfectly
- Nested tables and advanced layouts may lose some formatting

## License

Personal use

## Support

For issues or feature requests, check your Pandoc installation and ensure all files have proper read/write permissions.
