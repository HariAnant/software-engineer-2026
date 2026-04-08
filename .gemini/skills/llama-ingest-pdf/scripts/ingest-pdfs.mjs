import {
  SimpleDirectoryReader,
  VectorStoreIndex,
  storageContextFromDefaults,
} from "llamaindex";
import { LiteParse } from "@llamaindex/liteparse";
import { mkdir } from "fs/promises";
import { existsSync } from "fs";

async function main() {
  const directoryPath = process.argv[2];
  if (!directoryPath) {
    console.error("Please provide a directory path.");
    process.exit(1);
  }

  try {
    const parser = new LiteParse();

    const fileExtractor = { ".pdf": parser };

    const reader = new SimpleDirectoryReader();
    const documents = await reader.loadData({
        directoryPath,
        fileExtractor,
    });

    if (documents.length === 0) {
        console.log("No PDF documents found in the specified directory.");
        return;
    }


    const index = await VectorStoreIndex.fromDocuments(documents);

    const indexPath = "./.gemini/skill-generated/llama-ingest-pdf/index";
    if (!existsSync(indexPath)) {
        await mkdir(indexPath, { recursive: true });
    }
    
    const storageContext = await storageContextFromDefaults({
        persistDir: indexPath,
    });
    index.storageContext.persist(indexPath);


    console.log(`Successfully indexed ${documents.length} documents from ${directoryPath}.`);
    console.log(`Index saved to ${indexPath}`);

  } catch (e) {
    console.error("Error while ingesting PDFs:", e);
    process.exit(1);
  }
}

main();
