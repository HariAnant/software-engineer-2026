---
name: llama-ingest-pdf
description: Ingests PDF files from a directory using LlamaIndex and LiteParse to create a searchable vector index. Use this skill when you need to process and index PDF documents for querying locally.
---

# LlamaIndex PDF Ingestion (Lite)

This skill uses LlamaIndex and `@llamaindex/liteparse` to ingest PDF files from a specified directory, creating a searchable vector index locally. It is a lightweight, local-only solution for PDF ingestion.

## Workflow

1.  **Run Ingestion Script**: Execute the `ingest-pdfs.mjs` script, providing the path to the directory containing your PDF files.
2.  **Query the Index**: Once the index is created, you can use it to query your documents.

## Usage

### Ingesting PDFs

To ingest PDFs from a directory, run the following command:

```bash
node <path_to_skill>/scripts/ingest-pdfs.mjs <path_to_pdf_directory>
```

This will create a vector index in the `./.gemini/skill-generated/llama-ingest-pdf/index` directory.

### Querying the Index (Example)

After ingesting the documents, you can create a separate script to query the index. Here is an example of how you might do that:

```javascript
import {
  VectorStoreIndex,
  storageContextFromDefaults,
  serviceContextFromDefaults,
} from "llamaindex";
import { existsSync } from "fs";

async function main() {
  const indexPath = "./.gemini/skill-generated/llama-ingest-pdf/index";

  if (!existsSync(indexPath)) {
    console.error("Index not found. Please run the ingestion script first.");
    process.exit(1);
  }

  const storageContext = await storageContextFromDefaults({
    persistDir: indexPath,
  });
  const serviceContext = serviceContextFromDefaults({});

  const index = await VectorStoreIndex.init({
    storageContext,
    serviceContext,
  });

  const queryEngine = index.asQueryEngine();
  const response = await queryEngine.query("What is the main topic of the documents?");
  console.log(response.toString());
}

main();
```
