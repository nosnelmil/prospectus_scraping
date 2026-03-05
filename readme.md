# Prospectus Scraping

A Python project that scrapes, processes, and analyzes SGX IPO prospectus documents to extract key business information using AI and vector embeddings.

## Project Structure

```
prospectus_scraping/
├── main.py                 # Entry point; orchestrates scraping and processing
├── constants.py            # Configuration constants and API keywords
├── db.py                   # ChromaDB wrapper for vector storage
├── utils.py                # Text chunking utilities
├── open_ai_api.py          # OpenAI API integration
├── models/
│   ├── prospectus.py       # Prospectus dataclass and processing logic
│   └── prospectus_field.py # Field extraction models
├── prospectuses/           # Downloaded PDF files (created at runtime)
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Installation

### Prerequisites
- Python 3.13+
- pip for dependency management
- OpenAI API key

### Setup

1. **Clone/download the project**:
   ```bash
   cd prospectus_scraping
   ```

2. **Create a virtual environment**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # macOS/Linux
   # or
   .venv\Scripts\activate  # Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   Create a `.env` file in the project root with your OpenAI API key:
   ```
   OPENAI_API_KEY=your_api_key_here
   ```

## Usage

### Running the Scraper

```bash
python main.py
```

### Configuration

Edit `constants.py` to adjust:
- `TEST`: Set to `True` for test mode (processes fewer prospectuses and limits PDF pages to 50)
- `PROSPECTUSES_LINK`: SGX API endpoint for fetching prospectus listings
- `PROSPECTUS_KEYWORDS`: Keywords used for semantic search on extracted text

### Output

- `prospectus_data.xlsx`: Excel file containing extracted data for all processed prospectuses
- `prospectuses/`: Directory containing downloaded PDF files

## Performance

### Parallelization Strategy

The project uses two levels of parallel processing:

1. **Prospectus-level Threading** (`main.py`):
   - Uses `ThreadPoolExecutor` with 5 workers
   - Processes multiple prospectuses concurrently (I/O-bound: fetching PDFs, querying)

2. **Chunk-level Threading** (`prospectus.py`):
   - Uses `ThreadPoolExecutor` with 4 workers
   - Parallelizes storage of extracted chunks to ChromaDB (I/O-bound)
   - Text extraction and chunking remain sequential to avoid CPU overload

### Tips for Optimization

- Adjust `max_workers` in `main.py` and `prospectus.py` based on your machine specs
- Monitor CPU/memory usage with `htop` (macOS/Linux) or Task Manager (Windows)
- For large-scale processing, consider increasing workers gradually and testing

## Key Dependencies

- **PyPDF2**: PDF text extraction
- **ChromaDB**: Vector database for semantic search
- **requests**: HTTP client for scraping
- **BeautifulSoup4**: HTML parsing
- **OpenAI**: AI-powered field extraction
- **pandas**: Data manipulation and Excel export
- **python-dotenv**: Environment variable management

## Architecture

### Data Flow

```
Fetch SGX listing → Download PDFs → Extract text → Chunk text →
Store in ChromaDB → Query for keywords → Extract fields with AI → Export to Excel
```

### Key Classes

- **Prospectus**: Dataclass representing a single prospectus document with methods for fetching and processing
- **DB**: Wrapper around ChromaDB for storing and querying text chunks

## Error Handling

The project includes basic error handling for:
- Missing PDF links
- Failed PDF downloads
- Text extraction failures
- DB storage issues
- AI API errors

Check console output for warnings and errors during processing.

## Notes

- Each prospectus gets its own ChromaDB collection (named by prospectus ID)
- PDF files are saved locally in `prospectuses/` for archival purposes
- Text chunking uses a configurable strategy defined in `utils.py`
- OpenAI API calls are made during field extraction; monitor your API usage

## Future Enhancements

- Support for batch OpenAI API calls to reduce costs
- Improved error recovery and retry logic
- Progress tracking and resumable processing
- Support for other document formats (e.g., DOCX)
- Web UI for browsing extracted data
