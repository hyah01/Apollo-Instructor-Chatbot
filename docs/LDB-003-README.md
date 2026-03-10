# WELCOME TO LDB-003: Retrieval Augmented Generation (RAG)

In this course, you will implement Retrieval Augmented Generation (RAG) to enable your chatbot to dynamically search and retrieve information from an external knowledge base, improving citations from reference documents.

## Learning Objectives

Your goals are to:
1. Understand what Retrieval Augmented Generation (RAG) is and its significance in LLM applications.
2. Implement a document-based retrieval system using various technologies.
3. Handle off-topic queries and provide accurate citations in responses.
4. Utilize OCR tools to scan unclear text and rotated PDFs.

### Technical Materials
- Access the ChromaDB documentation at [https://docs.trychroma.com/](https://docs.trychroma.com/)
- Review the pdfplumber documentation at [https://github.com/jsvine/pdfplumber](https://github.com/jsvine/pdfplumber)
- Learn about OpenAI embeddings at [https://platform.openai.com/docs/guides/embeddings](https://platform.openai.com/docs/guides/embeddings)
- Explore Tesseract OCR documentation at [https://tesseract-ocr.github.io/](https://tesseract-ocr.github.io/)
- Learn more about how embedding works with the [Power of Cosine Similarity](https://medium.com/@charan4u/unlocking-the-power-of-cosine-similarity-the-heart-of-text-understanding-eed427df745a)

## Important Warnings and Guidance

### Implementation Order
- Implement text extraction and chunking.
- Set up the vector database storage pipeline.
- Create methods for retrieving semantically related documents.
- Integrate with LLM responses.

### Critical Integration Points
- Document ingestion must be efficient and reliable.
- The vector database must be properly configured.
- OCR must be used correctly.
- Retrieval must be fast and accurate.
- Citations must be clear and verifiable.

### Common Pitfalls

- **Data Structure**: Failing to structure extracted text into meaningful chunks can hinder retrieval. Ensure chunks maintain semantic meaning and include proper overlap.
- **Vector Database Setup**: Incorrect configuration of the vector database may lead to storage and retrieval issues. Double-check your embedding function and collection metadata settings.
- **Error Handling**: Inadequate error handling for API calls can result in unhandled exceptions. Always wrap API calls in try-except blocks and provide meaningful error messages.
- **OCR Configuration**: Ensure you are using OCR correctly with the PDF parse configuration. Verify page rotation settings match the actual PDF page orientations.
- **Chunk Size Problems**: Setting the chunk size too large can make retrieval results overly broad and not specific enough. Setting it too small may cause key information to be missed. Experiment with different chunk sizes and test retrieval quality during development.
- **Page Size**: When processing large PDFs, setting a very large page size can result in extremely long ingestion times. Always start with a smaller page size limit to quickly verify chunking and retrieval are working as expected before committing to scanning and ingesting the entire document.
- **Not Creating Helper Methods**: While the predefined methods are required, you can still create helper methods that would help you complete the tasks. Helper methods improve code readability and reusability.
- **Chunking Boundary Issues**: Not checking if the next chunk would exceed text length can create tiny, useless chunks at the end.
- **Missing Metadata**: Forgetting to include page_number and source in document metadata will make citations impossible. Always include all required metadata fields.
- **Distance Threshold Tuning**: Using the wrong distance threshold for your embedding model will return irrelevant results. Test different thresholds (0.1-0.4 for ada-002, 0.6-1.0 for 3-small) to find the optimal value.
- **ChromaDB Collection Reuse**: Not checking if documents already exist before processing can lead to duplicate entries. Always check metadata for existing sources before processing.

### Project Requirements
- Must support efficient document ingestion.
- Must generate accurate embeddings.
- Must provide relevant document retrieval.
- Must include proper citations.
- Must handle off-topic queries gracefully.

### Logging
- Remember to log outputs, processes, or anything that can help you debug your code

## Section LDB-003-1: Create a RAG Service

<details>
<summary>LDB-003-1</summary>

This section will cover setting up a RAG service that will be developed over the next few sections.

For more information about RAGs and What exactly is it read **Retrieval-Augmented Generation (RAG) and How It Improves LLM Responses** from your guidebook.

<details>
<summary>Hints</summary>

These hints are designed to assist you if you encounter challenges or feel stuck. However, we encourage you to attempt to follow the instructions independently first.

<details>
   <summary>Data Path</summary>
    <ul>
        <li>The data path should start with <code>apollo_mission_assistant/data/...</code></li>
    </ul>
</details>

</details>

### Implementation Steps:

1. **Create RAG Service:**

    In `settings.development.toml`, add:

    ```bash
    [default.rag_service]
    database = "chroma_db"
    collection = "apollo-mission"
    database_type = "persistent"
    pdf_configs = [
        "apollo_mission_assistant/data/pdf_config/emu_config.json",
        "apollo_mission_assistant/data/pdf_config/lunar_config.json"
    ]
    embedding_model = ""
    ```

    **IMPORTANT**: Remember to rebuild Docker for the setting to take effect

    Create `rag_service.py` in the `backend/apollo_mission_assistant/services/` directory:

    ```python
    import os
    import re
    import time
    import chromadb
    import pdfplumber
    from typing import List, Dict, Any, Optional
    from apollo_mission_assistant.utils.ocr import ocr_page
    from chromadb.utils import embedding_functions
    from apollo_mission_assistant.types import PdfParseConfig

    class RAGService:
        def __init__(self, config):
            """Initialize the RAG service with ChromaDB and OpenAI embeddings."""

            self.config = config
            # Initialize vector database client
            # The non-persistent client will be used for testing purposes.
            if config["rag_service"]["database_type"] == "persistent":
                self.vector_db = chromadb.PersistentClient(path=f"apollo_mission_assistant/data/{config['rag_service']['database']}")
            else:
                self.vector_db = chromadb.Client()

            # TODO: Create a collection using self.vector_db
            self.collection = ...
    ```

    ### Consider:
    By default, ChromaDB comes with a built-in embedding function. However, consider using other embedding models for better results,
    such as `text-embedding-ada-002` or `text-embedding-3-small`.

    Read [this](https://docs.trychroma.com/integrations/embedding-models/openai) for more information on how to use other embedding models

    ```python
        # Create the embedding function with supported configuration
        self.embedding_function = # TODO: Create embedding function here
        (
            api_key= # TODO: Add your API key
            model_name= # TODO: Add model name (e.g., "text-embedding-3-small")
        )

        # Create or get the collection with proper configuration
        self.collection = # TODO Create or get collection here
        (
            name= # TODO: Use collection name from config
            embedding_function=self.embedding_function,
            metadata={"hnsw:space": "cosine"}  # Explicitly set the similarity metric
        )
    ```

3. **Add Service To Dependencies:**

    Add the RAGService to the dependency injection. Create a singleton instance following the pattern from other services.

    In `backend/apollo_mission_assistant/core/dependencies.py`:
    ```python
    from apollo_mission_assistant.services.rag_service import RAGService

    _rag_service = None

    def get_rag_service() -> RAGService:
        """Get singleton instance of RAGService."""
        # TODO: Implement dependency injection
        pass
    ```

4. **Download The PDF Files:**

    Download the PDF files from the following links and place them in the `apollo_mission_assistant/data/pdf` directory:
    - [Apollo - EMU (Spacesuit)](https://www.techempower.com/wp-content/uploads/2025/09/Apollo%20-%20EMU%20(Spacesuit).pdf)
    - [Apollo - Lunar Module](https://www.techempower.com/wp-content/uploads/2025/09/Apollo%20-%20Lunar%20Module.pdf)

    **IMPORTANT**: Ensure the PDF filenames match exactly what the configuration expects (with spaces and special characters):
    - `Apollo - EMU (Spacesuit).pdf` (note the spaces and parentheses)
    - `Apollo - Lunar Module.pdf` (note the spaces)

5. **Test This Section**

    To check if you have initialized the RAG service correctly, run course 3 and test set 1.
    ```bash
    docker exec bootcamp-backend pytest -m 'course_03 and set_01'
    ```

</details>

## Section LDB-003-2: Extract Text from PDF Documents

<details>
<summary>LDB-003-2</summary>

This section will cover developing a document ingestion pipeline to load text into a vector database. We'll use `pdfplumber` for parsing PDF documents directly, and the OCR library `pytesseract` to parse PDFs without extractable text, such as scanned PDFs. The parsed text will be converted into structured chunks, such as sentences, paragraphs, sections, etc.

To simplify incorporating OCR processing into the text extraction step, we provide the necessary methods in the `utils/ocr.py` file for your implementation. Since the OCR process requires pages to be rotated correctly, configuration files for PDF parsing are provided in the `data/pdf_config` directory. If you encounter issues with OCR, see the [OCR-Specific Issues](#ocr-specific-issues) section below.

Consider examining the `utils/ocr.py` file to understand its functionality. In brief, it converts a page to an image, applies rotation if needed, processes the image, and converts it into a string.

For more information on using `pdfplumber`, see the [pdfplumber repository documentation](https://github.com/jsvine/pdfplumber).

<details>
<summary>Hints</summary>

These hints are designed to assist you if you encounter challenges or feel stuck. However, we encourage you to attempt to follow the instructions independently first. There are different ways to implement this, but here is one approach using the hints below.

<details>
   <summary>Parse Page</summary>
    <ul>
        <li>Either use <code>extract_text()</code> or <code>ocr_page()</code> based on the config</li>
        <li>Determine which tool to use based on the <code>config</code></li>
    </ul>
</details>

<details>
   <summary>Chunk Text - Common Bug: Missing Early Break Condition</summary>
    <ul>
       <li><strong>Problem:</strong> Not checking if next chunk would exceed text length</li>
       <li><strong>Example:</strong> Text = "Hello world this is a test" (27 chars), chunk_size = 30, overlap = 5</li>
       <ul>
            <li>Wrong: Always stepping by <code>chunk_size - overlap</code> without boundary check</li>
            <li>Result: Next chunk starts at position 25, but text is only 27 chars → tiny last chunk and the chunks don't have correct overlapping text</li>
            <li>Correct: Check <code>if (i + chunk_size) >= len(text): break</code> before stepping</li>
            <li>Result: Stops when there's not enough text left for a proper chunk</li>
       </ul>
       <li><strong>Fix:</strong> Add early break condition to prevent stepping beyond text boundaries</li>
    </ul>
</details>

<details>
   <summary>Chunking Text - Full Example</summary>
    <ul>
       <li><strong>Text:</strong> "Hello world this is a test" (27 characters)</li>
       <li><strong>Chunk size:</strong> 30 characters</li>
       <li><strong>Overlap:</strong> 5 characters</li>
    </ul>
    <strong>Wrong Result (Missing Boundary Check):</strong>
    <ul>
       <li>Text: "Hello world this is a test" (27 chars)</li>
       <li>Chunk 1: "Hello world this is a test" (27 chars)</li>
       <li>Last 5 Chars: "test"</li>
       <li>Next position: 25 (stepping by chunk_size - overlap = 30 - 5)</li>
       <li>Chunk 2: "t" (1 char) ← TOO SMALL!</li>
       <li>First 5 Chars: "t"</li>
       <li>Overlap Doesn't match!!</li>
    </ul>
    <strong>Correct Result (With Boundary Check):</strong>
    <ul>
       <li>Text: "Hello world this is a test" (27 chars)</li>
       <li>Chunk 1: "Hello world this is a test" (27 chars)</li>
       <li>Check: Would next chunk (starting at 25) exceed text length?</li>
       <li>25 + 30 = 55, but text is only 27 chars → YES, so BREAK</li>
       <li>Result: Only one chunk, which is correct!</li>
    </ul>
    <strong>Key Insight:</strong> The boundary check prevents creating tiny, useless chunks at the end when there isn't enough text left for a proper chunk with overlap.
</details>

<details>
   <summary>Choosing Chunk Parameters for Production</summary>
    <ul>
        <li><strong>For testing:</strong> The tests use small values (like chunk_size=100, overlap=20) to verify your chunking logic works correctly</li>
        <li><strong>For actual PDF processing:</strong> Start with <code>chunk_size=750</code> and <code>overlap=150</code></li>
        <li><strong>Why 750?</strong> Good balance between context (enough information per chunk for meaningful retrieval) and precision (focused enough to match specific queries)</li>
        <li><strong>Why 150 overlap?</strong> 20% overlap preserves context at boundaries without excessive duplication. Prevents splitting key phrases or sentences across chunks.</li>
        <li><strong>Experimentation encouraged:</strong> After getting retrieval working, try 500 or 1000 and observe how retrieval quality changes with different queries</li>
    </ul>
</details>

<details>
   <summary>Extract Text From PDF Strategy</summary>
    <ol>
        <li>Wrap everything in a try-except block to handle exceptions</li>
        <li>Use <code>pdfplumber</code> to scan through the PDF pages</li>
        <li>For each page, retrieve the text as a string and pay attention to the page limit</li>
        <li>Clean up text if needed using a helper method</li>
        <li>Chunk the text and store the text, page number, and source</li>
        <li>Return the chunks with metadata</li>
    </ol>
</details>

</details>

### Implementation Steps:

1. **Implement PDF Page Parsing Method:**

    Implement a method that will extract the text from a single Page object. Use both the `ocr_page` method provided in `utils/ocr.py`, and the text extraction methods provided by `pdfplumber` to extract the text from the PDF. Pass in the appropriate PDF config for its associated PDF to the method.

    The config will be used to determine if the page should be processed using OCR.

    Normally, you would allow the OCR to scan the page and retrieve the text from scanned documents, but to save time during development, we have provided config files for your OCR.

    To have a better understanding of `PdfParseConfig`, take a look at `types/PdfParseConfig.py`

    In `rag_service.py`:
    ```python
    #TODO: Add the Page type from pdfplumber
    from pdfplumber.page import Page

    def parse_page(
        self, page: Page, config: Optional[PdfParseConfig] = None
    ) -> str:
        """
        Parse a PDF page and return the text.

        Args:
            page: The pdfplumber page to parse
            config: The PDF config for the associated PDF

        Returns:
            The text from the page
        """

        #TODO: Implement this method using the OCR and pdfplumber methods

        pass
    ```

    To verify your implementation, run the test set 2.
    ```bash
    docker exec bootcamp-backend pytest -m 'course_03 and set_02'
    ```

2. **Implement Chunking Method:**

   Create a method to batch the text into structured chunks (paragraphs, sections, etc.). The chunks will be used later to feed into the vector database.

    ### Understanding Chunk Size and Overlap

    For this course, use **character-based chunking** (not word or sentence boundaries). This is standard practice in RAG systems because:
    - Embedding models work on tokens, which correlate with characters
    - More predictable and reliable than semantic chunking
    - Easier to implement correctly with consistent behavior

    **Recommended starting values:**
    - `chunk_size`: 500-1000 characters
    - `overlap`: 10-20% of chunk_size (e.g., 75-150 chars for 750 char chunks)

    **Why these ranges?**
    - Large enough to preserve context (750 chars ≈ 1-2 paragraphs of technical text)
    - Small enough for precise retrieval (focused chunks match queries better)
    - Overlap ensures important information isn't split at chunk boundaries

    The tests use small values to verify chunking logic. For actual PDF processing, you'll choose production values based on these guidelines.

    In `rag_service.py`:
    ```python
    def chunk_text(self, text: str, chunk_size: int, overlap: int) -> list[str]:
        """
        Split the text into fixed-size chunks with overlap. Use a smaller chunk size to avoid token limit issues.

        Args:
            text: The text to batch
            chunk_size: The maximum size of the chunks to split the text into
            overlap: The overlap between the chunks

        Returns:
            A list of chunks
        """

        # TODO: Implement text batching

        pass
    ```

    To verify your implementation, run the test set 3.
    ```bash
    docker exec bootcamp-backend pytest -m 'course_03 and set_03'
    ```

3. **Implement PDF Parsing Method:**

    Create a method that will iterate through the pages of a PDF, converting it into a list of dictionaries containing information about the extracted text. Use the `parse_page` and `chunk_text` methods to extract the chunks of parsed text from a PDF file.

    The `config` will be used to determine if the PDF should be processed using OCR. Use the `page_limit` to limit the number of pages to extract from the PDF to avoid needlessly processing the entire PDF as you develop your solution.

    In `rag_service.py`:
    ```python
    def extract_text_from_pdf(
        self,
        pdf_path: str,
        chunk_size: int,
        overlap: int,
        config: Optional[PdfParseConfig] = None,
        page_limit: Optional[int] = None
    ) -> list[dict]:
        """
        Extract text from a PDF file and return clean chunks with metadata.

        Args:
            pdf_path: The path to the PDF file.
            chunk_size: The size of the chunks to split the text into.
            overlap: The overlap between the chunks.
            config: The PDF config for the associated PDF.
            page_limit: The maximum number of pages to extract from the PDF.

        Returns:
            A list of dictionaries containing information about the extracted text
                - text: The chunk of text from the page
                - page_number: The page number of the extracted text
                - source: The document or filename of the extracted text
                - (other optional metadata)
        """

        # TODO: Implement PDF text extraction with the instructions above.

        # Be sure to take care of exceptions such as FileNotFoundError, ValueError, and general exceptions and raise them

        pass
    ```

    To verify your implementation, run the test set 4.
    ```bash
    docker exec bootcamp-backend pytest -m 'course_03 and set_04'
    ```

</details>

## Section LDB-003-3: Store Documents in the Vector Database

<details>
<summary>LDB-003-3</summary>

This section will cover storing documents in the ChromaDB database. Because ChromaDB automatically converts documents into embeddings, we don't need to create the embeddings ourselves.

For more information on [storing](https://docs.trychroma.com/docs/collections/add-data) and [retrieving](https://docs.trychroma.com/docs/querying-collections/query-and-get) documents, read the provided links and **_How Retrieval-Augmented Generation (RAG) Works with LLMs_** from the guidebook.

<details>
<summary>Hints</summary>

These hints are designed to assist you if you encounter challenges or feel stuck. However, we encourage you to attempt to follow the instructions independently first.

<details>
   <summary>Store Document</summary>
    <ul>
        <li>Create a list of unique IDs for each source (e.g., <code>["Apollo 11 - 1", "Apollo 11 - 2", etc.]</code> and <code>["Apollo 13 - 1", "Apollo 13 - 2"]</code>) using the <code>basename</code> of the PDF and incrementing <code>i</code></li>
        <li>Add the data to the collection using <code>.add()</code></li>
        <li>Provide page number and source in the metadata</li>
    </ul>
</details>

<details>
   <summary>Retrieve Document</summary>
    <ul>
        <li>Be sure to return an empty list if query is empty</li>
        <li>Use <code>self.collection.query</code> to retrieve the result</li>
        <li>Filter out the result and only retrieve data that have a <code>distance</code> less than or equal to the <code>distance_threshold</code></li>
        <li>ChromaDB returns results in a nested dictionary structure. Each result type (documents, distances, metadata) is organized as a list of lists, where the first index represents the query and the second index represents individual results.</li>
            <ul>
            <li>Example: to access the first document: <code>results["documents"][0][0]</code></li>
            <li>Example: to access the third distance: <code>results["distances"][0][2]</code></li>
            </ul>
    </ul>
</details>

<details>
   <summary>Process PDF Steps</summary>
    <ol>
        <li>Wrap everything in a try-except block to handle exceptions</li>
        <li>Handle PDF exceptions</li>
        <li>Check if PDF exists and check if the PDF already exists (Perhaps checking the source?)</li>
        <li>Retrieve the chunks of data with metadata</li>
        <li>Store the data as embeddings</li>
    </ol>
</details>

</details>

### Implementation Steps:

1. **Implement Chunk Storage Method:**

    Create a method that will store the chunks containing the text and metadata in the ChromaDB collection. Each chunk should be stored as a separate document in the collection with its metadata and unique ID.

    Rather than adding one document at a time, consider getting a list of documents, metadata, and ids to be added at the same time. This should speed up the process.

    In `rag_service.py`:
    ```python
    def store_documents(self, documents: list[dict]):
        """
        Store document chunks with metadata in the ChromaDB collection.

        Args:
            documents: List of dictionaries containing a text chunk and its metadata
            - text: The chunk of text from the page
            - page_number: The page number of the extracted text
            - source: The document or filename of the extracted text
        """

        # TODO: Implement chunk storage

        # NOTE: ChromaDB will not store None values, but it will store an empty string

        pass
    ```

    To verify your implementation, run the test set 5.
    ```bash
    docker exec bootcamp-backend pytest -m 'course_03 and set_05'
    ```

2. **Implement Retrieval Method:**

    Create a method that will retrieve the documents from the ChromaDB collection based on a query. ChromaDB will convert the query into an embedding and then search the collection for the most similar documents.

    Return the documents that best match the query. If no suitable documents are found, return an empty list.

    Filter out results with large distances (above the threshold), as those are documents with noise and irrelevant data. Consider retrieving more documents than needed (e.g., 5-10) and then filtering by distance threshold to find the most relevant ones. Adjust your threshold accordingly based on which embedding model you used in initialization. Remember to only return documents that are relevant enough (distance below the threshold).

    The distance might be different depending on which model you are using for embedding, so take a look around which model works best and which threshold works best for your model. Even if you are using the default embedding model, check the threshold to make sure it works efficiently.

    For the three recommended models, please explore the suggested ranges to determine the optimal threshold that yields the best results.

    `text-embedding-ada-002` : 0.1 - 0.4
    `text-embedding-3-small` : 0.6 - 1
    `default embedding` : 0.3 - 0.5

    For more information, go [here](https://docs.trychroma.com/docs/querying-collections/query-and-get)

    For a deeper understanding of how embeddings function using cosine similarity, please read [this article](https://medium.com/@charan4u/unlocking-the-power-of-cosine-similarity-the-heart-of-text-understanding-eed427df745a). It's a concise read packed with valuable insights!

    In `rag_service.py`:
    ```python
    # NOTE: Set the default distance_threshold based on your embedding model:
    # - text-embedding-ada-002: 0.1 - 0.4
    # - text-embedding-3-small: 0.6 - 1.0
    # - default embedding: 0.3 - 0.5
    def retrieve_documents(self, query: str, distance_threshold: float = 0.3, result_limit: int = 3) -> list[dict]:
        """
        Retrieve relevant documents from the ChromaDB collection based on a query.

        Args:
            query: The query to the ChromaDB collection to search for
            distance_threshold: The maximum distance to consider a document relevant
            result_limit: The maximum number of results to return

        Returns:
            A list of dictionaries containing the retrieved document and its metadata
                - document: The text of the document
                - distance: The distance between the query and the document
                - metadata: The metadata of the document (source, page_number, etc.)
        """

        # TODO: Implement document retrieval

        pass
    ```

    To verify your implementation, run the test set 6.
    ```bash
    docker exec bootcamp-backend pytest -m 'course_03 and set_06'
    ```

3. **Implement PDF Processing Method:**

    Create the main entry point for ingesting a PDF file into the ChromaDB collection. This method should convert the PDF into document chunks and then store the chunks in the ChromaDB collection. You should also define and pass in the `chunk_size` and `overlap` parameters here.

    ### Important Notes:
    1. You can simply delete the `chroma_db` directory in the `data` folder if you want to rerun `process_pdf` from scratch.
    2. This method should check if the PDF has already been processed and skip processing if it has. OCR is a slow process, so it is vital to avoid unnecessary repeated processing. One way to do this is to check the metadata of documents in the collection for existing sources. It should also verify whether the PDF file exists before processing.

    In `rag_service.py`:
    ```python
    def process_pdf(
        self,
        pdf_path: str,
        config: Optional[PdfParseConfig] = None,
        page_limit: Optional[int] = None,
    ):
        """
        Ingest a PDF file into the ChromaDB collection.

        Args:
            pdf_path: The path to the PDF file
            config: The PDF config for the associated PDF
            page_limit: The maximum number of pages to extract from the PDF
        """

        # TODO: Implement PDF processing

        # Handle exceptions such as FileNotFoundError, ValueError for when PDF doesn't exist, the file is not a PDF, or if it's an invalid PDF.

        pass
    ```

    To verify your implementation, run the test set 7.
    ```bash
    docker exec bootcamp-backend pytest -m 'course_03 and set_07'
    ```

4. **Prepare The RAG Service**

    The PDFs will need to be processed into the RAG service to prepare it for use. Add the method that will read the PDF paths from the settings file and process them into the RAG service.

    Make sure the PDF files are already downloaded into the `apollo_mission_assistant/data/pdf` directory.

    The primary purpose of the PDF configs is to help with OCR processing. Take a look at the configs in the `apollo_mission_assistant/data/pdf_config` directory to understand how they are used.

    If you are having issues with OCR processing, you can try to set the `page_limit` of `process_pdf` to a small number, such as 10 or 20, to avoid performing OCR on the entire PDF file while you are developing your solution.

    In `rag_service.py`:
    ```python
    #TODO: Add the import for the PDF configs
    from apollo_mission_assistant.utils.pdf import load_pdf_config_from_json

    def load_pdfs(self):
        """
        Prepare the RAG service by processing the PDF files.
        """

        pdf_config_paths = self.config["rag_service"]["pdf_configs"]
        pdf_configs = [load_pdf_config_from_json(path) for path in pdf_config_paths]

        for pdf_config in pdf_configs:
            self.process_pdf(pdf_config["path"], pdf_config)
    ```

5. **Update The RAG Service Constructor:**

    Add the call to the `load_pdfs` method in the `__init__` method of the `RAGService` class.

    In `rag_service.py`:
    ```python
    class RAGService:
        def __init__(self, config):
            ...
            # Other initialization code above...

            self.load_pdfs()
    ```

</details>

## Section LDB-003-4: Modify the AI Service to Use RAG

<details>
<summary>LDB-003-4</summary>

This section will work on integrating the RAG service into the LLM service.

### Implementation Steps:

1. **Instantiate The RAG service**

    To allow toggling the RAG functionality, the `rag_enabled` flag will be used to easily switch this on and off. This flag will be necessary for features introduced in later courses that will interfere with the RAG service's behavior.

    In the `llm_service.py` file:
    ```python
    class LLMService:
        def __init__(self, config):
            ...
            # Other initialization code above...

            self.rag_service = RAGService(config)
            self.rag_enabled = True
    ```

2. **Update ask_llm to use the RAG service:**

    The `ask_llm` method should be updated to utilize the RAG service to retrieve relevant documents and return a response based on that data. For this course, only requests with relevant documents available should be processed, while requests without relevant documents should return a suggestion to the user to try again with a different request.

    **Important Design Pattern:** When using RAG, retrieved documents should be used as context for the LLM call but **not stored** in the conversation history. This approach:
    - Keeps conversation history clean and focused on the actual conversation
    - Reduces token usage in future turns (documents are only used once)
    - Prevents history from becoming bloated with retrieved content
    - Allows fresh document retrieval for each query based on current context

    **Implementation Strategy:**

    > Note: You shouldn't store the retrieved documents directly in the conversation history. Either add them to a **copy** of the history (using the copy for the LLM but saving the unaltered original) or append them to a **copy** of the request (using the copy for the LLM but saving the unaltered original)

    1. Retrieve the conversation history (this will be stored permanently)
    2. Make a **copy** of the conversation history
    3. Retrieve relevant documents using the RAG service
    4. Insert the relevant documents into the **copy** of the history as additional context
    5. Send the **copy** (with documents) to the LLM for response generation
    6. Store the **original** history (without documents) + the generated response back to conversation history

    This way, the retrieved documents are used for context but don't pollute the stored conversation history.

    To allow the RAG feature to be toggleable, the `rag_enabled` flag should be checked in the `ask_llm` method to determine if RAG should be used.

    In the `llm_service.py` file:
    ```python
    def ask_llm(self, request: str, session_id: str):
        ...

        # TODO: Check for relevant documents for the request
        if self.rag_enabled:
            relevant_documents = ...
            # TODO: If no relevant documents are found, return a suggestion to the user to try again with a different request

            # Make a COPY of the history for LLM call (documents will be added here)
            history_with_docs = history.copy()  # Or use copy.deepcopy(history) if history contains nested dicts

            # TODO: Format and insert relevant documents into the copy of history as a system message
        else:
            relevant_documents = []

        # TODO: Add user request to the history copy (with documents if RAG enabled)
        # TODO: Send history_with_docs to LLM (this includes documents but won't be stored)
        # TODO: Get response from LLM

        # TODO: Store the ORIGINAL history (without documents) + user message + assistant response
        # This keeps the stored history clean

        ...
    ```

    To verify your implementation, run the test set 8.
    ```bash
    docker exec bootcamp-backend pytest -m 'course_03 and set_08'
    ```

3. **Update Response Format:**

    Returning a response with only a string does not provide enough structure to describe the included citations, so the return type of `ask_llm` will be updated to return a dictionary instead. This format will allow the citations to be easily parsed by anything that needs to ingest the response, such as the frontend.

    The response format should be:
    ```python
    response = {
        "response": "",         # The response from the LLM
        "citations": [          # A citation of each retrieved document
            {
                "text": "",
                "page_number": "",
                "source": ""
            }
        ]
    }
    ```

    For any responses without citations, or if the RAG feature is disabled, the citations field should be set to an empty list. Be sure to update all return statements to match the new response format, including error responses and exception handling.

    In the `llm_service.py` file:
    ```python
    def ask_llm(self, request: str, session_id: str):
        ...

        # TODO: Update any return values to match the new response format

        ...
    ```

    To verify your implementation, run the test set 9.
    ```bash
    docker exec bootcamp-backend pytest -m 'course_03 and set_09'
    ```

</details>

## Section LDB-003-5: Frontend Integration

<details>
<summary>LDB-003-5</summary>

Now that the response type has changed from a string to a dictionary, the backend and frontend need to be updated to support the new response format.

### Implementation Steps:

1. **Update Backend:**

    To support the new response format, update the endpoint in `apollo_mission_assistant/api/api_v1/endpoints/mission_support.py`. In the `MissionSupportResponse` class, add the `citations` field.

    In `mission_support.py`:
    ```python
    class MissionSupportResponse(BaseModel):
        ...
        # Other fields above...

        citations: list[dict[str, str]] = Field(..., description="Citations for the response")
    ```

2. **Update Endpoint Response:**

    In the `process_mission_request` method, update the `MissionSupportResponse` to use the new `citations` and `response` fields:

    ```python
    return MissionSupportResponse(
        response=llm_response["response"],
        success=True,
        followup_message="",
        citations=llm_response["citations"]
    )
    ```

3. **Update Frontend:**

    The frontend needs to be updated next to support the new response format. Locate the `MissionSupport.tsx` file in the `frontend/src/components` directory.

    Update the `Message` interface to include the `citations` field.

    In `MissionSupport.tsx`:
    ```typescript
    interface Message {
        // Other fields above...

        citations?: {
            text: string;
            page_number: string;
            source: string;
        }[];
    }
    ```

4. **Update User Assistant Message:**

    Update the `assistantMessage` to include the `citations` field.

    ```typescript
    const assistantMessage: Message = {
        // Other fields above...

        citations: (result.data as MissionSupportResponse).citations as {
          text: string;
          page_number: string;
          source: string;
        }[]
    };
    ```

5. **Add Citations Component:**

    Add a new `Citations` component to display the citations with messages.

    In `MissionSupport.tsx`:
    ```jsx
    const Citations = ({ citations }: { citations: Message["citations"] }) => {
        if (!citations || citations.length === 0) {
            return null;
        }

        return (
            <div className="citations">
                {citations.map((citation, index) => (
                    <div key={index} className="citation">
                        <p className="citation-text">{citation.text}</p>
                        <div className="citation-details">
                            <span className="citation-page-number">{citation.page_number}</span>
                            <span className="citation-source">{citation.source}</span>
                        </div>
                    </div>
                ))}
            </div>
        );
    };
    ```

    Update the `ChatMessage` component to use the `Citations` component.

    In `MissionSupport.tsx`:
    ```jsx
    const ChatMessage = ({ message }: { message: Message }) => {
        return (
            <div className={`message ${message.role}`}>
                <div className={`message-bubble ${message.role}`}>
                    <p className="message-text">{message.content}</p>
                    <Citations citations={message.citations} />
                    <MessageTimestamp message={message} />
                </div>
            </div>
        );
    };
    ```

6. **Update CSS:**

    Finally, update the CSS for the citations in the `MissionSupport.css` file.

    In `MissionSupport.css`:
    ```css
    .citations {
        display: flex;
        flex-direction: column;
        gap: 0.5rem;
    }

    .citation {
        background-color: #f9fafb;
        border-radius: 0.75rem;
        padding: 1rem;
        border: 1px solid #f3f4f6;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.15);
    }

    .citation-text {
        font-size: 0.75rem;
        letter-spacing: -0.01em;
        font-family: monospace;
    }

    .citation-details {
        display: flex;
        justify-content: space-between;
        gap: 0.5rem;
        font-size: 0.875rem;
        color: #6b7280;
        margin-top: 0.5rem;
    }

    .citation-page-number {
        font-weight: 500;
    }

    .citation-source {
        font-weight: 500;
    }
    ```

</details>

## Frontend Testing
<details>
<summary>Frontend Testing</summary>

If you encounter TypeScript errors related to the `citations` field, such as:
```typescript
citations: (result.data as MissionSupportResponse).citations as {
```

This typically means the frontend's auto-generated API client is out of sync with the backend API schema. To resolve this:

1. **Rebuild the Docker containers** to regenerate the API client:
   ```sh
   docker compose down
   docker compose up --build
   ```

2. The API client is auto-generated from the OpenAPI specification, so rebuilding ensures the frontend TypeScript types match the backend response structure.

Once rebuilt, navigate to `http://localhost:5173/` to test if your RAG service is working properly and that you have set up the frontend configuration correctly.

Consider using the prompt "What is the Apollo pressure garments?" to see if you are able to get a proper response using the documents as evidence. This prompt should allow for 2-3 sources to be returned. Ensure that you are displaying all the resources related to the prompt answer.

The first run might be slow since we are finally running `process_pdf` on the large PDF files.

**Important:** Remember to first run it with a `page_limit` (e.g., 10-20 pages) to ensure it works correctly, and then remove the limit and run it one more time to process the full documents.


</details>

## Testing

To ensure functionality and reliability, you must verify your code passes all LDB-003 tests. For the sake of proper testing, please do NOT modify the tests for the current course. You are free to add additional tests if you see necessary. Upon getting approval to move on to course 4 by an instructor, you are free to modify these tests to test for regressions as some tests may no longer work upon course 4 changes.

Use the checklist below to ensure you have covered all requirements:

- [ ] All unit tests in Course 3 (`course_03`) pass successfully
- [ ] All manual tests in Course 3 (Manual Testing below) pass successfully

### Running Tests

To run all tests for the course:
```bash
docker exec bootcamp-backend pytest -m 'course_03'
```

To run tests for specific sections:
```bash
docker exec bootcamp-backend pytest -m 'course_03 and set_01'
docker exec bootcamp-backend pytest -m 'course_03 and set_02'
# ... and so on
```

To run individual tests by name:
```bash
docker exec bootcamp-backend pytest -k 'Name Of Test'
```

To include logging during testing to help debug issues, include the `--log-cli-level=INFO -s` flags:
```sh
docker exec bootcamp-backend pytest --log-cli-level=INFO -s -k 'Test Name Here'
docker exec bootcamp-backend pytest --log-cli-level=INFO -s -m 'course_03 and set_01'
```

If you want more information or if some tests fail and it doesn't fully tell you what's wrong, then use `-vv` instead of `-v`:
```bash
docker exec bootcamp-backend pytest -vv -m 'course_03 and set_01'
```

### Manual Testing

Test your implementation through the frontend at `http://localhost:5173/`:

1. **Test Document Retrieval:**
   - Ask: "What is the Apollo pressure garments?" (should return 2-3 sources)
   - Verify that citations are displayed with page numbers and source names
   - Check that the response includes information from the PDF documents

2. **Test Off-Topic Queries:**
   - Ask: "What's the weather today?" (should suggest trying a different request if no relevant documents found)
   - Verify that the system gracefully handles queries without relevant documents

### Expected Outcomes

- All unit tests should pass without errors
- PDF text extraction should correctly parse both regular and OCR-required pages
- Text chunking should create properly sized chunks with correct overlap
- Documents should be successfully stored in ChromaDB with proper metadata
- Document retrieval should return relevant results based on query similarity
- RAG integration should provide accurate citations with source and page numbers
- Frontend should display citations correctly with proper formatting

### Troubleshooting

If you encounter any issues while running tests:

- **Check the console output for error messages**: Look for specific error messages that indicate what went wrong
- **Verify PDF files are downloaded**: Ensure PDF files are in `apollo_mission_assistant/data/pdf` with exact filenames (including spaces and special characters)
- **Check ChromaDB initialization**: Verify that the vector database is properly initialized and the collection exists
- **Verify embedding model configuration**: Ensure your embedding model is correctly configured in settings
- **Check distance threshold**: If retrieval isn't working, try adjusting the `distance_threshold` parameter based on your embedding model
- **Ensure session data is being stored**: Verify that conversation history is being properly maintained
- **Check API keys**: Ensure that all required API keys are correctly set in the configuration

#### OCR-Specific Issues {#ocr-specific-issues}

**Slow Performance:**
- OCR is a slow process, taking around 1-5 seconds per page to process
- When initially developing, work on a small number of pages (use `page_limit=10` or `page_limit=20`) to test the process before running OCR on the entire document
- The EMU PDF file is roughly 150 pages, while the Lunar PDF file is roughly 900 pages long
- Consider processing PDFs in batches during development

**Extraction Issues:**
- Configurations for PDF parsing are provided in the `data/pdf_config` files with the appropriate rotation for each page
- Verify that your `parse_page` method correctly applies rotation based on the config
- If using your own PDF files, consider implementing a rotation check or manually defining the rotation in `data/pdf_config`

**Common Error Messages:**
- `FileNotFoundError`: Check that PDF files are in the correct directory with exact filenames
- `ValueError` or `Invalid PDF`: Verify the PDF file is not corrupted and is a valid PDF
- `ConnectionError` or embedding errors: Check your OpenAI API key and embedding model configuration
- Empty retrieval results: Adjust `distance_threshold` or verify documents were properly stored

<br/><br/>
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission