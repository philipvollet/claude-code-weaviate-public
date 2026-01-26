# Weaviate Documentation

> Comprehensive guides and references for Weaviate, the open-source vector database.


## weaviate

Complete documentation for Weaviate, the open-source vector database for AI applications.

- [Weaviate Database](/weaviate): Complete documentation for Weaviate, the open-source vector database for AI applications.

### api

API documentation covering REST, GraphQL, and gRPC interfaces for Weaviate database operations.

- [APIs](/weaviate/api): API documentation covering REST, GraphQL, and gRPC interfaces for Weaviate database operations.

#### rest

- [Weaviate Documentation](/weaviate/api/rest)

#### graphql

GraphQL and gRPC API documentation for flexible querying and data retrieval in Weaviate.

- [Search (GraphQL | gRPC)](/weaviate/api/graphql): GraphQL and gRPC API documentation for flexible querying and data retrieval in Weaviate.
- [Additional operators](/weaviate/api/graphql/additional-operators): Syntax reference for additional operators that extend query functionality (limits, sorting, grouping, etc.).
- [Additional properties (metadata)](/weaviate/api/graphql/additional-properties): GraphQL API guide for accessing metadata and additional properties to enrich query results with extra context.
- [Overview](/weaviate/api/graphql/aggregate): Aggregation queries documentation for performing calculations and statistical operations on Weaviate data sets.
- [Explore](/weaviate/api/graphql/explore): Explore function reference for discovering data relationships when single inference modules are enabled.
- [Conditional filters](/weaviate/api/graphql/filters): GraphQL filtering documentation for applying conditional logic to refine search results.
- [Object-level queries (Get)](/weaviate/api/graphql/get): Fetch data from Weaviate with GraphQL's get queries for efficient retrieval.
- [Search operators](/weaviate/api/graphql/search-operators): GraphQL search operators guide for advanced query construction and precise data targeting techniques.

#### grpc

gRPC API integration guide for high-performance, efficient communication with Weaviate database instances.

- [gRPC](/weaviate/api/grpc): gRPC API integration guide for high-performance, efficient communication with Weaviate database instances.

### benchmarks

Performance benchmarks and evaluation metrics for Weaviate's vector database capabilities across various use cases.

- [Benchmarks](/weaviate/benchmarks): Performance benchmarks and evaluation metrics for Weaviate's vector database capabilities across various use cases.

#### ann

Approximate Nearest Neighbor performance benchmarks measuring Weaviate's search accuracy and speed in real-world scenarios.

- [ANN Benchmark](/weaviate/benchmarks/ann): Approximate Nearest Neighbor performance benchmarks measuring Weaviate's search accuracy and speed in real-world scenarios.

### best-practices

Expert recommendations and optimization strategies for maximizing Weaviate performance.

- [Best practices & tips](/weaviate/best-practices): Expert recommendations and optimization strategies for maximizing Weaviate performance.

#### code-generation

Tips and techniques for using generative AI models to write better Weaviate-related code.

- [AI-assisted Weaviate code generation](/weaviate/best-practices/code-generation): Tips and techniques for using generative AI models to write better Weaviate-related code.

### client-libraries

Overview of Weaviate client libraries and SDKs for seamless integration across programming languages.

- [Client Libraries / SDKs](/weaviate/client-libraries): Overview of Weaviate client libraries and SDKs for seamless integration across programming languages.

#### community

Community-developed Weaviate client libraries and integrations for additional language support.

- [Community clients](/weaviate/client-libraries/community): Community-developed Weaviate client libraries and integrations for additional language support.

#### csharp

Official C# client library documentation for integrating Weaviate with .NET applications and services.

- [C#](/weaviate/client-libraries/csharp): Official C# client library documentation for integrating Weaviate with .NET applications and services.

#### go

Official Go client library documentation for integrating Weaviate with Go applications and services.

- [Go](/weaviate/client-libraries/go): Official Go client library documentation for integrating Weaviate with Go applications and services.

#### java

Official Java v6 client library documentation for integrating Weaviate with Java applications and services.

- [Java](/weaviate/client-libraries/java): Official Java v6 client library documentation for integrating Weaviate with Java applications and services.
- [Java v5](/weaviate/client-libraries/java/java-v5): Official Java client library documentation for integrating Weaviate with Java applications and services.

#### python

Official Python client library documentation for integrating Weaviate with Python applications and services.

- [Python](/weaviate/client-libraries/python): Official Python client library documentation for integrating Weaviate with Python applications and services.
- [Async API](/weaviate/client-libraries/python/async): Asynchronous Python client documentation for high-performance, non-blocking Weaviate operations.
- [Notes and best practices](/weaviate/client-libraries/python/notes-best-practices): Python client best practices, optimization tips, and recommended implementation patterns for Weaviate.

#### typescript

Official TypeScript/JavaScript client library documentation for integrating Weaviate with web applications.

- [JavaScript and TypeScript](/weaviate/client-libraries/typescript): Official TypeScript/JavaScript client library documentation for integrating Weaviate with web applications.
- [Notes and best practices](/weaviate/client-libraries/typescript/notes-best-practices): TypeScript client optimization guidelines and recommended implementation patterns for web development.

### concepts

Foundational concepts and architecture principles behind Weaviate's vector search and AI database capabilities.

- [Concepts](/weaviate/concepts): Foundational concepts and architecture principles behind Weaviate's vector search and AI database capabilities.

#### cluster

Multi-node cluster architecture and horizontal scaling strategies for high-availability Weaviate deployments.

- [Horizontal Scaling](/weaviate/concepts/cluster): Multi-node cluster architecture and horizontal scaling strategies for high-availability Weaviate deployments.

#### data

Core data object concepts, schema design, and data organization principles in Weaviate.

- [Data structure](/weaviate/concepts/data): Core data object concepts, schema design, and data organization principles in Weaviate.

#### data-import

Theoretical explanation of client-side and server-side batch imports.

- [Data import](/weaviate/concepts/data-import): Theoretical explanation of client-side and server-side batch imports.

#### filtering

Filtered vector search capabilities combining semantic similarity with structured scalar filtering.

- [Filtering](/weaviate/concepts/filtering): Filtered vector search capabilities combining semantic similarity with structured scalar filtering.

#### indexing

Overview of Weaviate's indexing systems for optimized search performance and data retrieval efficiency.

- [Indexing](/weaviate/concepts/indexing): Overview of Weaviate's indexing systems for optimized search performance and data retrieval efficiency.
- [Inverted indexes](/weaviate/concepts/indexing/inverted-index): Inverted index architecture for efficient keyword search and filtering with performance improvements.

#### interface

RESTful, GraphQL and gRPC API interfaces with client library support for Weaviate integration.

- [Interface](/weaviate/concepts/interface): RESTful, GraphQL and gRPC API interfaces with client library support for Weaviate integration.

#### modules

Modular architecture overview for extending Weaviate functionality with specialized add-on components.

- [Modules](/weaviate/concepts/modules): Modular architecture overview for extending Weaviate functionality with specialized add-on components.

#### replication-architecture

Multi-node data replication design for high availability, reliability, and improved database performance.

- [Replication Architecture](/weaviate/concepts/replication-architecture): Multi-node data replication design for high availability, reliability, and improved database performance.
- [Cluster Architecture](/weaviate/concepts/replication-architecture/cluster-architecture): Node behavior and cluster coordination mechanisms in Weaviate's distributed replication system.
- [Consistency](/weaviate/concepts/replication-architecture/consistency): Replication factor configuration and data consistency models across Weaviate cluster replicas.
- [Use Cases (Motivation)](/weaviate/concepts/replication-architecture/motivation): Four key use cases demonstrating the benefits and configuration requirements for Weaviate replication.
- [Multi-Data center](/weaviate/concepts/replication-architecture/multi-dc): Future multi-data center replication capabilities for distributed deployments across geographic regions.
- [Philosophy](/weaviate/concepts/replication-architecture/philosophy): Design principles and user-centric approach behind Weaviate's replication architecture decisions.

#### reranking

Search result reordering techniques using alternative models to improve search relevance and accuracy.

- [Reranking](/weaviate/concepts/reranking): Search result reordering techniques using alternative models to improve search relevance and accuracy.

#### resources

CPU, memory, and GPU resource planning guidelines for optimal Weaviate performance at scale.

- [Resource Planning](/weaviate/concepts/resources): CPU, memory, and GPU resource planning guidelines for optimal Weaviate performance at scale.

#### search

Overview of search capabilities designed for billion-scale datasets and real-time queries.

- [Search](/weaviate/concepts/search): Overview of search capabilities designed for billion-scale datasets and real-time queries.
- [Hybrid search](/weaviate/concepts/search/hybrid-search): Combined vector (semantic) and keyword search leveraging semantic similarity and exact keyword matching strengths.
- [Keyword Search (BM25)](/weaviate/concepts/search/keyword-search): Exact token-based matching using BM25 algorithm for precise keyword and phrase searching.
- [Vector Search](/weaviate/concepts/search/vector-search): Similarity-based semantic search using vector embeddings for text, images, audio, and multimodal data.

#### storage

Persistent, fault-tolerant storage architecture for objects, vectors, and inverted index management.

- [Storage](/weaviate/concepts/storage): Persistent, fault-tolerant storage architecture for objects, vectors, and inverted index management.

#### vector-index

Dynamic vector indexing with HNSW and flat indexes for speed-optimized similarity search operations.

- [Vector Indexing](/weaviate/concepts/vector-index): Dynamic vector indexing with HNSW and flat indexes for speed-optimized similarity search operations.

#### vector-quantization

Vector compression techniques reducing memory footprint and costs while improving search speed performance.

- [Compression (Vector Quantization)](/weaviate/concepts/vector-quantization): Vector compression techniques reducing memory footprint and costs while improving search speed performance.

### config-refs

Configuration reference guides covering collections, data types, distances, and optimization settings.

- [Configuration](/weaviate/config-refs): Configuration reference guides covering collections, data types, distances, and optimization settings.

#### collections

Reference for Weaviate collection parameters.

- [Collection definition](/weaviate/config-refs/collections): Reference for Weaviate collection parameters.

#### datatypes

Weaviate schema data types reference for defining object properties and field specifications.

- [Property data types](/weaviate/config-refs/datatypes): Weaviate schema data types reference for defining object properties and field specifications.

#### distances

Distance metric options for vector similarity calculations and search result ranking algorithms.

- [Distance metrics](/weaviate/config-refs/distances): Distance metric options for vector similarity calculations and search result ranking algorithms.

#### indexing

- [Inverted index](/weaviate/config-refs/indexing/inverted-index): Reference for inverted index parameters in Weaviate.
- [Vector index](/weaviate/config-refs/indexing/vector-index): Reference for vector index types and parameters in Weaviate.

### configuration

Configure and manage key operational aspects of your Weaviate instance with these guides:

- [How to configure Weaviate](/weaviate/configuration): Configure and manage key operational aspects of your Weaviate instance with these guides:

#### authz-authn

Authentication and authorization are closely related concepts, and sometimes abbreviated as AuthN and AuthZ. Authentication (AuthN) is the process of verifying the identity of a user, while authorization (AuthZ) is the process of determining what permissions the user has.

- [Authentication and authorization](/weaviate/configuration/authz-authn): Authentication and authorization are closely related concepts, and sometimes abbreviated as AuthN and AuthZ. Authentication (AuthN) is the process of verifying the identity of a user, while authorization (AuthZ) is the process of determining what permissions the user has.

#### compression

Uncompressed vectors can be large. Compressed vectors lose some information, but they use fewer resources and can be very cost effective.

- [Compression](/weaviate/configuration/compression): Uncompressed vectors can be large. Compressed vectors lose some information, but they use fewer resources and can be very cost effective.
- [Binary Quantization (BQ)](/weaviate/configuration/compression/bq-compression): Binary quantization (BQ) is a vector compression technique that can reduce the size of a vector.
- [Multi-vector encodings](/weaviate/configuration/compression/multi-vectors): Multi-vector embeddings represent a single data object, like a document or image, using a set of multiple vectors rather than a single vector. This approach allows for a more granular capture of semantic information, as each vector can represent different parts of the object. However, this leads to a significant increase in memory consumption, as multiple vectors are stored for each item.
- [Product Quantization (PQ)](/weaviate/configuration/compression/pq-compression): To configure HNSW, see Configuration: Vector index.
- [Rotational Quantization (RQ)](/weaviate/configuration/compression/rq-compression): Rotational quantization (RQ) is a fast vector compression technique that offers significant performance benefits. Two RQ variants are available in Weaviate:
- [Scalar Quantization (SQ)](/weaviate/configuration/compression/sq-compression): Scalar quantization (SQ) is a vector compression technique that can reduce the size of a vector.
- [Uncompressed vector embeddings](/weaviate/configuration/compression/uncompressed): You can opt-out of using vector quantization to compress your vector data.

#### hnsw-snapshots

Learn about HNSW snapshots in Weaviate for faster startup times and how to manage them.

- [HNSW Snapshots](/weaviate/configuration/hnsw-snapshots): Learn about HNSW snapshots in Weaviate for faster startup times and how to manage them.

#### modules

Weaviate's functionality can be customized by using modules. This page explains how to enable and configure modules.

- [Modules](/weaviate/configuration/modules): Weaviate's functionality can be customized by using modules. This page explains how to enable and configure modules.

#### rbac

Role-based access control (RBAC) is generally available in Weaviate from version v1.29.

- [RBAC Overview](/weaviate/configuration/rbac): Role-based access control (RBAC) is generally available in Weaviate from version v1.29.
- [Manage groups](/weaviate/configuration/rbac/manage-groups): When using OIDC for authentication, you can leverage user groups defined in your identity provider (like Keycloak, Okta, or Auth0) to manage permissions in Weaviate. The user's group memberships are passed to Weaviate in the OIDC token.
- [Manage roles](/weaviate/configuration/rbac/manage-roles): Role-based access control (RBAC) is generally available in Weaviate from version v1.29.
- [Manage users](/weaviate/configuration/rbac/manage-users): Role-based access control (RBAC) is generally available in Weaviate from version v1.29.

### connections

Connect a client application to a Weaviate instance:

- [Connect to Weaviate](/weaviate/connections): Connect a client application to a Weaviate instance:

#### connect-cloud

Follow these steps to connect to a Weaviate Cloud (WCD) instance.

- [Weaviate Cloud](/weaviate/connections/connect-cloud): Follow these steps to connect to a Weaviate Cloud (WCD) instance.

#### connect-custom

The Python Client v4 and the TypeScript Client v3 provide helper methods for common connection types. They also provide custom methods for when you need additional connection configuration.

- [Custom connections](/weaviate/connections/connect-custom): The Python Client v4 and the TypeScript Client v3 provide helper methods for common connection types. They also provide custom methods for when you need additional connection configuration.

#### connect-embedded

For more details on using Embedded Weaviate, see Embedded Weaviate.

- [Embedded Weaviate](/weaviate/connections/connect-embedded): For more details on using Embedded Weaviate, see Embedded Weaviate.

#### connect-local

Follow these steps to connect to a locally hosted Weaviate instance.

- [Local instances](/weaviate/connections/connect-local): Follow these steps to connect to a locally hosted Weaviate instance.

#### connect-query

The Query application (query tool) is a browser-based GraphQL IDE. The Query tool is available in the Weaviate Cloud (WCD) console.

- [Connect with Query App](/weaviate/connections/connect-query): The Query application (query tool) is a browser-based GraphQL IDE. The Query tool is available in the Weaviate Cloud (WCD) console.

### guides

Explore our concise guides to configure, manage, and query Weaviate.

- [How-to manuals and Guides](/weaviate/guides): Explore our concise guides to configure, manage, and query Weaviate.

### manage-collections

Use the following guides for detailed instructions and concepts related to specific Weaviate features. Learn how to perform basic collection operations, configure vectorizers, integrate models, implement multi-tenancy or multi-node setups, migrate data, and manage cross-references.

- [Manage collections](/weaviate/manage-collections): Use the following guides for detailed instructions and concepts related to specific Weaviate features. Learn how to perform basic collection operations, configure vectorizers, integrate models, implement multi-tenancy or multi-node setups, migrate data, and manage cross-references.

#### collection-aliases

Collection aliases allow you to create alternative names for your collections. This is useful for migrating between collections without downtime, A/B testing, or providing more convenient names for collections. An alias acts as a reference to a collection - when you query and manage objects using an alias name, Weaviate automatically routes the request to the target collection.

- [Collection aliases](/weaviate/manage-collections/collection-aliases): Collection aliases allow you to create alternative names for your collections. This is useful for migrating between collections without downtime, A/B testing, or providing more convenient names for collections. An alias acts as a reference to a collection - when you query and manage objects using an alias name, Weaviate automatically routes the request to the target collection.

#### collection-operations

Every object in Weaviate belongs to exactly one collection. Use the examples on this page to manage your collections.

- [Basic collection operations](/weaviate/manage-collections/collection-operations): Every object in Weaviate belongs to exactly one collection. Use the examples on this page to manage your collections.

#### cross-references

Use cross-references to establish directional relationships between collections.

- [Cross-references](/weaviate/manage-collections/cross-references): Use cross-references to establish directional relationships between collections.

#### generative-reranker-models

Visit the Vectorizer and vector config guide to find out how to configure an embedding model for your collection or to fine-tune the vector index settings.

- [Generative and reranker models](/weaviate/manage-collections/generative-reranker-models): Visit the Vectorizer and vector config guide to find out how to configure an embedding model for your collection or to fine-tune the vector index settings.

#### inverted-index

Learn how-to configure the inverted index parameters and set the tokenization type for properties.

- [Inverted index](/weaviate/manage-collections/inverted-index): Learn how-to configure the inverted index parameters and set the tokenization type for properties.

#### migrate

Learn how to migrate data within Weaviate for easy data handling.

- [Migrate data](/weaviate/manage-collections/migrate): Learn how to migrate data within Weaviate for easy data handling.

#### multi-node-setup

Replication settings

- [Multi-node setup](/weaviate/manage-collections/multi-node-setup): Replication settings

#### multi-tenancy

Multi-tenancy provides data isolation. Each tenant is stored on a separate shard. Data stored in one tenant is not visible to another tenant. If your application serves many different users, multi-tenancy keeps their data private and makes database operations more efficient.

- [Multi-tenancy operations](/weaviate/manage-collections/multi-tenancy): Multi-tenancy provides data isolation. Each tenant is stored on a separate shard. Data stored in one tenant is not visible to another tenant. If your application serves many different users, multi-tenancy keeps their data private and makes database operations more efficient.

#### tenant-states

Manage tenant states in Weaviate to support multitenancy and secure data separation.

- [Manage tenant states & temperature](/weaviate/manage-collections/tenant-states): Manage tenant states in Weaviate to support multitenancy and secure data separation.

#### time-to-live

Time to live (TTL) was introduced in Weaviate v1.35.0 as a technical preview feature.

- [Time to live (TTL)](/weaviate/manage-collections/time-to-live): Time to live (TTL) was introduced in Weaviate v1.35.0 as a technical preview feature.

#### vector-config

Specify a vectorizer

- [Vectorizer and vector index config](/weaviate/manage-collections/vector-config): Specify a vectorizer

### manage-objects

Learn the fundamental CRUD (Create, Read, Update, Delete) operations for Weaviate objects. The following guides provide detailed steps for creating single objects, batch importing, reading specific objects, retrieving all objects, updating existing objects, and deleting objects within your collections.

- [Manage objects](/weaviate/manage-objects): Learn the fundamental CRUD (Create, Read, Update, Delete) operations for Weaviate objects. The following guides provide detailed steps for creating single objects, batch importing, reading specific objects, retrieving all objects, updating existing objects, and deleting objects within your collections.

#### create

The examples on this page demonstrate how to create individual objects in Weaviate.

- [Create objects](/weaviate/manage-objects/create): The examples on this page demonstrate how to create individual objects in Weaviate.

#### delete

Weaviate allows object deletion by id or by a set of criteria.

- [Delete objects](/weaviate/manage-objects/delete): Weaviate allows object deletion by id or by a set of criteria.

#### import

Batch imports are an efficient way to add multiple data objects and cross-references.

- [Batch import](/weaviate/manage-objects/import): Batch imports are an efficient way to add multiple data objects and cross-references.

#### read

Instead of querying your database, you can use an ID to retrieve individual objects.

- [Read objects](/weaviate/manage-objects/read): Instead of querying your database, you can use an ID to retrieve individual objects.

#### read-all-objects

Weaviate provides the necessary APIs to iterate through all your data. This is useful when you want to manually copy/migrate your data (and vector embeddings) from one place to another.

- [Read all objects](/weaviate/manage-objects/read-all-objects): Weaviate provides the necessary APIs to iterate through all your data. This is useful when you want to manually copy/migrate your data (and vector embeddings) from one place to another.

#### update

Weaviate allows partial or complete object updates.

- [Update objects](/weaviate/manage-objects/update): Weaviate allows partial or complete object updates.

### mcp


#### docs-mcp-server

The Weaviate Docs MCP Server brings instant access to Weaviate's documentation directly into your AI development environment. Built on the Model Context Protocol (MCP), this server integrates seamlessly with tools like Claude Desktop and Cursor, allowing you to query Weaviate's documentation without leaving your IDE.

- [Weaviate Docs MCP Server](/weaviate/mcp/docs-mcp-server): The Weaviate Docs MCP Server brings instant access to Weaviate's documentation directly into your AI development environment. Built on the Model Context Protocol (MCP), this server integrates seamlessly with tools like Claude Desktop and Cursor, allowing you to query Weaviate's documentation without leaving your IDE.

### model-providers

Weaviate integrates with a variety of self-hosted and API-based models from a range of providers.

- [Model provider integrations](/weaviate/model-providers): Weaviate integrates with a variety of self-hosted and API-based models from a range of providers.

#### anthropic

Anthropic offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with Anthropic's APIs, allowing users to leverage Anthropic's models directly from the Weaviate Database.

- [Anthropic + Weaviate](/weaviate/model-providers/anthropic): Anthropic offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with Anthropic's APIs, allowing users to leverage Anthropic's models directly from the Weaviate Database.
- [Anthropic Generative AI with Weaviate](/weaviate/model-providers/anthropic/generative): Weaviate's integration with Anthropic's APIs allows you to access their models' capabilities directly from Weaviate.

#### anyscale

Anyscale offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with Anyscale's Endpoints APIs, allowing users to leverage Anyscale's models directly from the Weaviate Database.

- [Anyscale + Weaviate](/weaviate/model-providers/anyscale): Anyscale offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with Anyscale's Endpoints APIs, allowing users to leverage Anyscale's models directly from the Weaviate Database.
- [Anyscale Generative AI with Weaviate](/weaviate/model-providers/anyscale/generative): Weaviate's integration with Anyscale's Endpoints APIs allows you to access their models' capabilities directly from Weaviate.

#### aws

AWS offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with AWS's APIs, allowing users to leverage AWS's models directly from the Weaviate Database.

- [AWS + Weaviate](/weaviate/model-providers/aws): AWS offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with AWS's APIs, allowing users to leverage AWS's models directly from the Weaviate Database.
- [AWS Embeddings with Weaviate](/weaviate/model-providers/aws/embeddings): Weaviate's integration with AWS's SageMaker and Bedrock APIs allows you to access their models' capabilities directly from Weaviate.
- [AWS Generative AI with Weaviate](/weaviate/model-providers/aws/generative): AWS Generative Model Provider

#### cohere

Cohere offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with Cohere's APIs, allowing users to leverage Cohere's models directly from the Weaviate Database.

- [Cohere + Weaviate](/weaviate/model-providers/cohere): Cohere offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with Cohere's APIs, allowing users to leverage Cohere's models directly from the Weaviate Database.
- [Cohere Embeddings with Weaviate](/weaviate/model-providers/cohere/embeddings): Weaviate's integration with Cohere's APIs allows you to access their models' capabilities directly from Weaviate.
- [Cohere Multimodal Embeddings with Weaviate](/weaviate/model-providers/cohere/embeddings-multimodal): Weaviate's integration with Cohere's APIs allows you to access their models' capabilities directly from Weaviate.
- [Cohere Generative AI with Weaviate](/weaviate/model-providers/cohere/generative): Cohere Generative Model Provider
- [Cohere Reranker Models with Weaviate](/weaviate/model-providers/cohere/reranker): Cohere Reranker Model Provider

#### contextualai

Contextual AI offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with Contextual AI's APIs, allowing users to leverage Contextual AI's models directly from the Weaviate Database.

- [Contextual AI + Weaviate](/weaviate/model-providers/contextualai): Contextual AI offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with Contextual AI's APIs, allowing users to leverage Contextual AI's models directly from the Weaviate Database.
- [Contextual AI Generative AI with Weaviate](/weaviate/model-providers/contextualai/generative): Contextual AI Generative Model Provider
- [Contextual AI Reranker Models with Weaviate](/weaviate/model-providers/contextualai/reranker): Contextual AI Reranker Model Provider

#### databricks

Databricks offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with Databricks' Foundation Model APIs, allowing users to leverage Databricks' models directly from the Weaviate Database.

- [Databricks + Weaviate](/weaviate/model-providers/databricks): Databricks offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with Databricks' Foundation Model APIs, allowing users to leverage Databricks' models directly from the Weaviate Database.
- [Databricks Embeddings with Weaviate](/weaviate/model-providers/databricks/embeddings): Weaviate's integration with Databricks' APIs allows you to access models hosted on their platform directly from Weaviate.
- [Databricks Generative AI with Weaviate](/weaviate/model-providers/databricks/generative): Weaviate's integration with Databricks' APIs allows you to access their models' capabilities directly from Weaviate.

#### friendliai

FriendliAI offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with FriendliAI APIs, allowing users to leverage FriendliAI's inference engine within the Weaviate Database.

- [FriendliAI + Weaviate](/weaviate/model-providers/friendliai): FriendliAI offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with FriendliAI APIs, allowing users to leverage FriendliAI's inference engine within the Weaviate Database.
- [FriendliAI Generative AI with Weaviate](/weaviate/model-providers/friendliai/generative): Weaviate's integrations with FriendliAI APIs allow you to access their models' capabilities directly from Weaviate.

#### google

Google offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with Google Gemini API and Google Vertex AI APIs, allowing users to leverage Google's models directly from the Weaviate Database.

- [Google + Weaviate](/weaviate/model-providers/google): Google offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with Google Gemini API and Google Vertex AI APIs, allowing users to leverage Google's models directly from the Weaviate Database.
- [Google Text Embeddings with Weaviate](/weaviate/model-providers/google/embeddings): Weaviate's integration with Google Gemini API and Google Vertex AI APIs allows you to access their models' capabilities directly from Weaviate.
- [Google Multimodal Embeddings with Weaviate](/weaviate/model-providers/google/embeddings-multimodal): Weaviate's integration with Google Vertex AI APIs allows you to access their models' capabilities directly from Weaviate.
- [Google Generative AI with Weaviate](/weaviate/model-providers/google/generative): Google Generative Model Provider

#### gpt4all

This integration is deprecated and will be removed in a future release. We recommend using alternative model providers for new projects.

- [GPT4All + Weaviate](/weaviate/model-providers/gpt4all): This integration is deprecated and will be removed in a future release. We recommend using alternative model providers for new projects.
- [GPT4All Embeddings with Weaviate](/weaviate/model-providers/gpt4all/embeddings): This integration is deprecated and will be removed in a future release. We recommend using alternative model providers for new projects.

#### huggingface

Hugging Face offers a wide range of models for natural language processing. Weaviate seamlessly integrates with Hugging Face's Inference API, allowing users to leverage Hugging Face Hub's models directly from the Weaviate Database.

- [Hugging Face + Weaviate](/weaviate/model-providers/huggingface): Hugging Face offers a wide range of models for natural language processing. Weaviate seamlessly integrates with Hugging Face's Inference API, allowing users to leverage Hugging Face Hub's models directly from the Weaviate Database.
- [Hugging Face Embeddings with Weaviate](/weaviate/model-providers/huggingface/embeddings): Weaviate's integration with Hugging Face's APIs allows you to access their models' capabilities directly from Weaviate.

#### imagebind

Meta's ImageBind library can be used with a wide range of models for natural language processing. Weaviate seamlessly integrates with the ImageBind library, allowing users to leverage compatible models directly from the Weaviate Database.

- [Locally Hosted ImageBind + Weaviate](/weaviate/model-providers/imagebind): Meta's ImageBind library can be used with a wide range of models for natural language processing. Weaviate seamlessly integrates with the ImageBind library, allowing users to leverage compatible models directly from the Weaviate Database.
- [Locally Hosted ImageBind Embeddings + Weaviate](/weaviate/model-providers/imagebind/embeddings-multimodal): Weaviate's integration with the Meta ImageBind library allows you to access its capabilities directly from Weaviate. The ImageBind model supports multiple modalities (text, image, audio, video, thermal, IMU and depth).

#### jinaai

Jina AI offers a wide range of models for natural language processing. Weaviate seamlessly integrates with Jina AI's APIs, allowing users to leverage Jina AI's models directly from the Weaviate Database.

- [Jina AI + Weaviate](/weaviate/model-providers/jinaai): Jina AI offers a wide range of models for natural language processing. Weaviate seamlessly integrates with Jina AI's APIs, allowing users to leverage Jina AI's models directly from the Weaviate Database.
- [Jina AI Embeddings with Weaviate](/weaviate/model-providers/jinaai/embeddings): Weaviate's integration with Jina AI's APIs allows you to access their models' capabilities directly from Weaviate.
- [Jina AI ColBERT Embeddings with Weaviate](/weaviate/model-providers/jinaai/embeddings-colbert): Weaviate's integration with Jina AI's APIs allows you to access their models' capabilities directly from Weaviate.
- [Jina AI Multimodal Embeddings with Weaviate](/weaviate/model-providers/jinaai/embeddings-multimodal): Weaviate's integration with Jina AI's APIs allows you to access their models' capabilities directly from Weaviate.
- [Jina AI Reranker Models with Weaviate](/weaviate/model-providers/jinaai/reranker): Weaviate's integration with Jina AI's APIs allows you to access their models' capabilities directly from Weaviate.

#### kubeai

KubeAI provides offers a wide range of models for natural language processing and generation through OpenAI-style API endpoints. Weaviate seamlessly integrates with KubeAI's APIs, allowing users to leverage any KubeAI models directly from the Weaviate Database.

- [KubeAI + Weaviate](/weaviate/model-providers/kubeai): KubeAI provides offers a wide range of models for natural language processing and generation through OpenAI-style API endpoints. Weaviate seamlessly integrates with KubeAI's APIs, allowing users to leverage any KubeAI models directly from the Weaviate Database.
- [KubeAI Embeddings with Weaviate](/weaviate/model-providers/kubeai/embeddings): Implement KubeAI embeddings in Weaviate to enrich data with contextual vectors.
- [KubeAI Generative AI with Weaviate](/weaviate/model-providers/kubeai/generative): Set up generative models with KubeAI in Weaviate for creative data outputs.

#### mistral

Mistral offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with Mistral's APIs, allowing users to leverage Mistral's models directly from the Weaviate Database.

- [Mistral + Weaviate](/weaviate/model-providers/mistral): Mistral offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with Mistral's APIs, allowing users to leverage Mistral's models directly from the Weaviate Database.
- [Mistral Embeddings with Weaviate](/weaviate/model-providers/mistral/embeddings): Use Mistral embeddings with Weaviate for high-quality vector search results.
- [Mistral Generative AI with Weaviate](/weaviate/model-providers/mistral/generative): Weaviate's integration with Mistral's APIs allows you to access their models' capabilities directly from Weaviate.

#### model2vec

The Model2Vec library allows you to easily run a range of embeddings models on your own device as lightweight, static models. Weaviate seamlessly integrates with the Model2Vec library, allowing users to leverage compatible models directly from the Weaviate Database.

- [Model2Vec + Weaviate](/weaviate/model-providers/model2vec): The Model2Vec library allows you to easily run a range of embeddings models on your own device as lightweight, static models. Weaviate seamlessly integrates with the Model2Vec library, allowing users to leverage compatible models directly from the Weaviate Database.
- [Model2Vec Embeddings with Weaviate](/weaviate/model-providers/model2vec/embeddings): Weaviate's integration with Model2Vec's models allows you to access their models' capabilities directly from Weaviate.

#### nvidia

NVIDIA NIM microservices offer a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with NVIDIA, allowing users to leverage the inference engine within the Weaviate Database.

- [NVIDIA + Weaviate](/weaviate/model-providers/nvidia): NVIDIA NIM microservices offer a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with NVIDIA, allowing users to leverage the inference engine within the Weaviate Database.
- [NVIDIA Embeddings with Weaviate](/weaviate/model-providers/nvidia/embeddings): Weaviate's integration with NVIDIA's APIs allows you to access their models' capabilities directly from Weaviate.
- [NVIDIA Multimodal Embeddings with Weaviate](/weaviate/model-providers/nvidia/embeddings-multimodal): Weaviate's integration with NVIDIA's APIs allows you to access their models' capabilities directly from Weaviate.
- [NVIDIA Generative AI with Weaviate](/weaviate/model-providers/nvidia/generative): Weaviate's integrations with NVIDIA NIM API allows you to access their models' capabilities directly from Weaviate.
- [NVIDIA Reranker Models with Weaviate](/weaviate/model-providers/nvidia/reranker): NVIDIA Reranker Model Provider

#### octoai

OctoAI offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with OctoAI's APIs, allowing users to leverage OctoAI's models directly from the Weaviate Database.

- [OctoAI + Weaviate (Deprecated)](/weaviate/model-providers/octoai): OctoAI offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with OctoAI's APIs, allowing users to leverage OctoAI's models directly from the Weaviate Database.
- [OctoAI Embeddings with Weaviate](/weaviate/model-providers/octoai/embeddings): Weaviate's integration with OctoAI's APIs allows you to access their models' capabilities directly from Weaviate.
- [OctoAI Generative AI with Weaviate](/weaviate/model-providers/octoai/generative): Weaviate's integration with OctoAI's APIs allows you to access open source and their models' capabilities directly from Weaviate.

#### ollama

The Ollama library allows you to easily run a wide range of models on your own device. Weaviate seamlessly integrates with the Ollama library, allowing users to leverage compatible models directly from the Weaviate Database.

- [Ollama + Weaviate](/weaviate/model-providers/ollama): The Ollama library allows you to easily run a wide range of models on your own device. Weaviate seamlessly integrates with the Ollama library, allowing users to leverage compatible models directly from the Weaviate Database.
- [Ollama Embeddings with Weaviate](/weaviate/model-providers/ollama/embeddings): Ollama Embedding Provider
- [Ollama Generative AI with Weaviate](/weaviate/model-providers/ollama/generative): Ollama Generative Model Provider

#### openai

OpenAI offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with OpenAI's APIs, allowing users to leverage OpenAI's models directly from the Weaviate Database.

- [OpenAI + Weaviate](/weaviate/model-providers/openai): OpenAI offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with OpenAI's APIs, allowing users to leverage OpenAI's models directly from the Weaviate Database.
- [OpenAI Embeddings with Weaviate](/weaviate/model-providers/openai/embeddings): OpenAI Embedding Model Provider
- [OpenAI Generative AI with Weaviate](/weaviate/model-providers/openai/generative): OpenAI Generative Model Provider

#### openai-azure

Microsoft Azure offers a wide range of OpenAI models for natural language processing and generation. Weaviate seamlessly integrates with Microsoft Azure's APIs, allowing users to leverage OpenAI's models directly from the Weaviate Database.

- [Azure OpenAI + Weaviate](/weaviate/model-providers/openai-azure): Microsoft Azure offers a wide range of OpenAI models for natural language processing and generation. Weaviate seamlessly integrates with Microsoft Azure's APIs, allowing users to leverage OpenAI's models directly from the Weaviate Database.
- [Azure OpenAI Embeddings with Weaviate](/weaviate/model-providers/openai-azure/embeddings): Weaviate's integration with Azure OpenAI's APIs allows you to access their models' capabilities directly from Weaviate.
- [Azure OpenAI Generative AI with Weaviate](/weaviate/model-providers/openai-azure/generative): OpenAI-Azure Generative Model Provider

#### transformers

Hugging Face's Transformers library can be used with a wide range of models for natural language processing. Weaviate seamlessly integrates with the Transformers library, allowing users to leverage compatible models directly from the Weaviate Database.

- [Locally Hosted Transformers + Weaviate](/weaviate/model-providers/transformers): Hugging Face's Transformers library can be used with a wide range of models for natural language processing. Weaviate seamlessly integrates with the Transformers library, allowing users to leverage compatible models directly from the Weaviate Database.
- [Locally Hosted Transformers Text Embeddings + Weaviate](/weaviate/model-providers/transformers/embeddings): Weaviate's integration with the Hugging Face Transformers library allows you to access their models' capabilities directly from Weaviate.
- [Locally Hosted Transformers Embeddings + Weaviate (Custom Image)](/weaviate/model-providers/transformers/embeddings-custom-image): Transformers Custom Image Embeddings
- [Locally Hosted CLIP Embeddings + Weaviate](/weaviate/model-providers/transformers/embeddings-multimodal): Transformers Multimodal Embeddings
- [Locally Hosted CLIP Embeddings + Weaviate (Custom Image)](/weaviate/model-providers/transformers/embeddings-multimodal-custom-image): Transformers Custom Image Multimodal Embeddings
- [Locally Hosted Transformers Reranker Models with Weaviate](/weaviate/model-providers/transformers/reranker): Enhance search results with the transformers reranker module in Weaviate.

#### voyageai

Voyage AI offers a wide range of models for natural language processing. Weaviate seamlessly integrates with Voyage AI's APIs, allowing users to leverage Voyage AI's models directly from the Weaviate Database.

- [Voyage AI + Weaviate](/weaviate/model-providers/voyageai): Voyage AI offers a wide range of models for natural language processing. Weaviate seamlessly integrates with Voyage AI's APIs, allowing users to leverage Voyage AI's models directly from the Weaviate Database.
- [Voyage AI Embeddings with Weaviate](/weaviate/model-providers/voyageai/embeddings): Weaviate's integration with Voyage AI's APIs allows you to access their models' capabilities directly from Weaviate.
- [VoyageAI Multimodal Embeddings with Weaviate](/weaviate/model-providers/voyageai/embeddings-multimodal): Weaviate's integration with VoyageAI's APIs allows you to access their models' capabilities directly from Weaviate.
- [Voyage AI reranker models with Weaviate](/weaviate/model-providers/voyageai/reranker): VoyageAI Reranker Model Provider

#### weaviate

Weaviate Embeddings offers vectorizer models to Weaviate Cloud users, allowing users to leverage Weaviate Embeddings' models directly from a Weaviate Cloud database instance.

- [Weaviate Embeddings](/weaviate/model-providers/weaviate): Weaviate Embeddings offers vectorizer models to Weaviate Cloud users, allowing users to leverage Weaviate Embeddings' models directly from a Weaviate Cloud database instance.
- [Weaviate Embeddings - Text Embeddings](/weaviate/model-providers/weaviate/embeddings): Weaviate Embeddings models can be accessed directly from a Weaviate Cloud instance.
- [Weaviate Embeddings - Multimodal Embeddings](/weaviate/model-providers/weaviate/embeddings-multimodal): Weaviate Embeddings models can be accessed directly from a Weaviate Cloud instance.

#### xai

xAI offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with xAI's APIs, allowing users to leverage xAI's models directly from the Weaviate Database.

- [xAI + Weaviate](/weaviate/model-providers/xai): xAI offers a wide range of models for natural language processing and generation. Weaviate seamlessly integrates with xAI's APIs, allowing users to leverage xAI's models directly from the Weaviate Database.
- [xAI Generative AI with Weaviate](/weaviate/model-providers/xai/generative): Weaviate's integrations with xAI's API allows you to access their models' capabilities directly from Weaviate.

### modules

Learn about Weaviate modules to extend its functionality.

- [Reference - Modules](/weaviate/modules): Learn about Weaviate modules to extend its functionality.

#### custom-modules

Explore custom modules in Weaviate for personalized data management features.

- [Custom modules](/weaviate/modules/custom-modules): Explore custom modules in Weaviate for personalized data management features.

#### img2vec-neural

For new projects, we recommend using the Transformers multi-modal integration module instead of img2vec-neural. This uses CLIP models, which uses a more modern model architecture than resnet models used in img2vec-neural. CLIP models are also multi-modal, meaning they can handle both images and text and therefore applicable to a wider range of use cases.

- [ResNet Image Vectorizer](/weaviate/modules/img2vec-neural): For new projects, we recommend using the Transformers multi-modal integration module instead of img2vec-neural. This uses CLIP models, which uses a more modern model architecture than resnet models used in img2vec-neural. CLIP models are also multi-modal, meaning they can handle both images and text and therefore applicable to a wider range of use cases.

#### model_providers

Looking for vectorizer, generative AI, or reranker integration docs?

- [Model Provider Integrations](/weaviate/modules/model_providers): Looking for vectorizer, generative AI, or reranker integration docs?

#### ner-transformers

Integrate NER Transformers in Weaviate to identify and categorize entities in text.

- [Named Entity Recognition](/weaviate/modules/ner-transformers): Integrate NER Transformers in Weaviate to identify and categorize entities in text.

#### qna-openai

Currently, qna-openai is not maintained and uses older models such as gpt-3.5-turbo-instruct. For new projects, we recommend using the OpenAI generative integration instead of qna-openai.

- [Question Answering - OpenAI](/weaviate/modules/qna-openai): Currently, qna-openai is not maintained and uses older models such as gpt-3.5-turbo-instruct. For new projects, we recommend using the OpenAI generative integration instead of qna-openai.

#### qna-transformers

Add QnA Transformers to Weaviate for accurate question answering and insights.

- [Question Answering - transformers](/weaviate/modules/qna-transformers): Add QnA Transformers to Weaviate for accurate question answering and insights.

#### ref2vec-centroid

Enhance vector search with Ref2Vec Centroid for stronger data representations.

- [Ref2Vec Centroid Vectorizer](/weaviate/modules/ref2vec-centroid): Enhance vector search with Ref2Vec Centroid for stronger data representations.

#### spellcheck

Integrate spellcheck in Weaviate to improve text data quality and search accuracy.

- [Spell Check](/weaviate/modules/spellcheck): Integrate spellcheck in Weaviate to improve text data quality and search accuracy.

#### sum-transformers

Summarize data efficiently using the SUM Transformers module in Weaviate.

- [Summarization](/weaviate/modules/sum-transformers): Summarize data efficiently using the SUM Transformers module in Weaviate.

#### text2vec-contextionary

Use Text2Vec Contextionary in Weaviate for improved context-based text vectorization.

- [Contextionary Vectorizer](/weaviate/modules/text2vec-contextionary): Use Text2Vec Contextionary in Weaviate for improved context-based text vectorization.

#### usage-modules

Add the usage module to collect and upload usage analytics data to Google Cloud Storage (GCS) or AWS S3.

- [Usage Module](/weaviate/modules/usage-modules): Add the usage module to collect and upload usage analytics data to Google Cloud Storage (GCS) or AWS S3.

### more-resources

These pages can help with common questions:

- [More resources](/weaviate/more-resources): These pages can help with common questions:

#### example-datasets

Multi-Modal Text/Image search using CLIP

- [Example datasets](/weaviate/more-resources/example-datasets): Multi-Modal Text/Image search using CLIP

#### example-use-cases

This page illustrates various use cases for vector databases by way of open-source demo projects. You can fork and modify any of them.

- [Example use cases and demos](/weaviate/more-resources/example-use-cases): This page illustrates various use cases for vector databases by way of open-source demo projects. You can fork and modify any of them.

#### faq

General

- [FAQ](/weaviate/more-resources/faq): General

#### glossary

Access a glossary of terms for better understanding Weaviate concepts.

- [Glossary](/weaviate/more-resources/glossary): Access a glossary of terms for better understanding Weaviate concepts.

#### performance

Weaviate uses different types of indexes to achieve performance goals.  This page focuses on HNSW and inverted indexes.

- [Index types and performance](/weaviate/more-resources/performance): Weaviate uses different types of indexes to achieve performance goals.  This page focuses on HNSW and inverted indexes.

#### write-great-bug-reports

Write great bug reports!

- [How to write great bug reports](/weaviate/more-resources/write-great-bug-reports): Write great bug reports!

### quickstart

Weaviate is an open-source vector database built to power AI applications. This quickstart guide will show you how to:

- [Quickstart: With Cloud resources](/weaviate/quickstart): Weaviate is an open-source vector database built to power AI applications. This quickstart guide will show you how to:

#### local

Weaviate is an open-source vector database built to power AI applications. This quickstart guide will show you how to:

- [Quickstart: Locally hosted with Docker](/weaviate/quickstart/local): Weaviate is an open-source vector database built to power AI applications. This quickstart guide will show you how to:

### recipes

This page contains recipes for common Weaviate operations. You can also check out the original Jupyter Notebooks the recipes where created from.

- [Weaviate Recipes (code examples)](/weaviate/recipes): This page contains recipes for common Weaviate operations. You can also check out the original Jupyter Notebooks the recipes where created from.

#### hybrid_search_mistral_embed

Open In Colab

- [Hybrid Search with Mistral](/weaviate/recipes/hybrid_search_mistral_embed): Open In Colab

#### multi-vector-colipali-rag

Open In Colab

- [Multimodal RAG over PDFs using ColQwen2, Qwen2.5, and Weaviate](/weaviate/recipes/multi-vector-colipali-rag): Open In Colab

#### rag_llama_3.1_nemotron_51b_instruct

Open In Colab

- [Generative Search with NVIDIA](/weaviate/recipes/rag_llama_3.1_nemotron_51b_instruct): Open In Colab

#### rag_titan-text-express-v1_bedrock

Open In Colab

- [Generative search (RAG) with AWS Bedrock](/weaviate/recipes/rag_titan-text-express-v1_bedrock): Open In Colab

#### similarity_search_embed_multilingual_v2.0

Open In Colab

- [Similarity Search with Cohere](/weaviate/recipes/similarity_search_embed_multilingual_v2.0): Open In Colab

#### weaviate_embeddings_service

Open In Colab

- [Weaviate Embedding Service](/weaviate/recipes/weaviate_embeddings_service): Open In Colab

### release-notes

These are the release notes for the last five minor releases:

- [Release Notes](/weaviate/release-notes): These are the release notes for the last five minor releases:

#### known-issues

This page documents significant known issues in Weaviate, their symptoms, and recommended resolutions. Use the table below to find issues that may be affecting you, and their status.

- [Known issues](/weaviate/release-notes/known-issues): This page documents significant known issues in Weaviate, their symptoms, and recommended resolutions. Use the table below to find issues that may be affecting you, and their status.

### search

Use these query and search how-to guides to find the data you want.

- [Query and search](/weaviate/search): Use these query and search how-to guides to find the data you want.

#### aggregate

Aggregate queries process the result set to return calculated results. Use aggregate queries for groups of objects or the entire result set.

- [Aggregate data](/weaviate/search/aggregate): Aggregate queries process the result set to return calculated results. Use aggregate queries for groups of objects or the entire result set.

#### basics

With Weaviate you can query your data using vector similarity search, keyword search, or a mix of both with hybrid search. You can control what object properties and metadata to return.

- [Search patterns and basics](/weaviate/search/basics): With Weaviate you can query your data using vector similarity search, keyword search, or a mix of both with hybrid search. You can control what object properties and metadata to return.

#### bm25

Weaviate BM25 keyword search documentation covering basic queries, search operators, scoring, property targeting, weighting, tokenization, filtering and fuzzy matching.

- [Keyword search](/weaviate/search/bm25): Weaviate BM25 keyword search documentation covering basic queries, search operators, scoring, property targeting, weighting, tokenization, filtering and fuzzy matching.

#### filters

Filters let you include, or exclude, particular objects from your result set based on provided conditions.

- [Filters](/weaviate/search/filters): Filters let you include, or exclude, particular objects from your result set based on provided conditions.

#### generative

Retrieval Augmented Generation (RAG) combines information retrieval with generative AI models.

- [Retrieval Augmented Generation (RAG)](/weaviate/search/generative): Retrieval Augmented Generation (RAG) combines information retrieval with generative AI models.

#### hybrid

Hybrid search combines the results of a vector search and a keyword (BM25F) search by fusing the two result sets.

- [Hybrid search](/weaviate/search/hybrid): Hybrid search combines the results of a vector search and a keyword (BM25F) search by fusing the two result sets.

#### image

Image search uses an image as a search input to perform vector similarity search.

- [Image search](/weaviate/search/image): Image search uses an image as a search input to perform vector similarity search.

#### multi-vector

In a multi-target vector search, Weaviate searches multiple target vector spaces concurrently. These results are combined using a "join strategy" to produce a single set of search results.

- [Multiple target vectors](/weaviate/search/multi-vector): In a multi-target vector search, Weaviate searches multiple target vector spaces concurrently. These results are combined using a "join strategy" to produce a single set of search results.

#### query-agent

The Weaviate Query Agent enables users to perform Weaviate searches or ask questions about their data using natural language.

- [Query Agent search](/weaviate/search/query-agent): The Weaviate Query Agent enables users to perform Weaviate searches or ask questions about their data using natural language.

#### rerank

Reranking modules reorder the search result set according to a different set of criteria or a different (e.g. more expensive) algorithm.

- [Reranking](/weaviate/search/rerank): Reranking modules reorder the search result set according to a different set of criteria or a different (e.g. more expensive) algorithm.

#### similarity

Vector search returns the objects with most similar vectors to that of the query.

- [Vector similarity search](/weaviate/search/similarity): Vector search returns the objects with most similar vectors to that of the query.

### starter-guides

This section helps you to get started with Weaviate.

- [Starter guides](/weaviate/starter-guides): This section helps you to get started with Weaviate.

#### custom-vectors

Weaviate is a vector database. Vector databases store data objects and vectors that represent those objects. The vector embedding is also called an "embedding."

- [Quickstart: Bring your own vectors](/weaviate/starter-guides/custom-vectors): Weaviate is a vector database. Vector databases store data objects and vectors that represent those objects. The vector embedding is also called an "embedding."

#### generative

Get started with generative search in Weaviate for personalized data retrieval.

- [Retrieval augmented generation (RAG)](/weaviate/starter-guides/generative): Get started with generative search in Weaviate for personalized data retrieval.

#### managing-collections

Begin with collection definition setup in Weaviate to structure your data effectively.

- [Collection definitions (schemas)](/weaviate/starter-guides/managing-collections): Begin with collection definition setup in Weaviate to structure your data effectively.
- [Scaling limits with collections](/weaviate/starter-guides/managing-collections/collections-scaling-limits): If you see an error that the collection count limit has been reached, it means you can't create any more collections. This limit aims to ensure Weaviate remains performant. If your instance already exceeds the limit, Weaviate will not allow the creation of any new collections. Existing collections will not be deleted.

#### managing-resources

Learn to manage resources effectively in Weaviate for optimized performance.

- [Managing resources (Hot, Warm, Cold)](/weaviate/starter-guides/managing-resources): Learn to manage resources effectively in Weaviate for optimized performance.
- [Compression](/weaviate/starter-guides/managing-resources/compression): Weaviate stores vector embeddings, also called "embeddings" or simply "vectors." Each element of a vector embedding is a dimension. The values are commonly stored as 32 bit floats. A single vector with 1536 dimensions uses about 6 KB of storage.
- [Indexing](/weaviate/starter-guides/managing-resources/indexing): Weaviate uses two types of indexes to facilitate fast, scalable search and filtering. It uses vector indexes for vector searches and inverted indexes for filtering and keyword searches.
- [Tenant states](/weaviate/starter-guides/managing-resources/tenant-states): Multi-tenant collections enable you to efficiently manage isolated subsets of data using the same schema and configuration. Weaviate supports the following tenant states:

#### which-weaviate

Weaviate can be configured and deployed in many different ways. Important configuration decisions include:

- [Weaviate configurations](/weaviate/starter-guides/which-weaviate): Weaviate can be configured and deployed in many different ways. Important configuration decisions include:

### testing

A blank docs page for testing purposes

- [Testing](/weaviate/testing): A blank docs page for testing purposes

### tutorials

Explore Weaviate tutorials for practical guidance on data management and queries.

- [Tutorials](/weaviate/tutorials): Explore Weaviate tutorials for practical guidance on data management and queries.

#### collection-aliases

Learn how to migrate Weaviate collections without service interruption using aliases

- [Zero-downtime collection migration with aliases](/weaviate/tutorials/collection-aliases): Learn how to migrate Weaviate collections without service interruption using aliases

#### cross-references

Learn to use cross-references in Weaviate for connected data insights.

- [Manage relationships with cross-references](/weaviate/tutorials/cross-references): Learn to use cross-references in Weaviate for connected data insights.

#### import

Learn how to import data efficiently using client-side and server-side batching in Weaviate

- [Batch data import](/weaviate/tutorials/import): Learn how to import data efficiently using client-side and server-side batching in Weaviate

#### modules

Learn about Weaviate modules and enhance your data solutions with specialized features.

- [Modules - an introduction](/weaviate/tutorials/modules): Learn about Weaviate modules and enhance your data solutions with specialized features.

#### multi-vector-embeddings

Learn how to use multi-vector embeddings in Weaviate.

- [Multi-vector embeddings (ColBERT, ColPali, etc.)](/weaviate/tutorials/multi-vector-embeddings): Learn how to use multi-vector embeddings in Weaviate.

#### query

Learn effective query techniques in Weaviate to retrieve accurate results.

- [Queries in detail](/weaviate/tutorials/query): Learn effective query techniques in Weaviate to retrieve accurate results.

#### quick-tour-of-weaviate

This tutorial will show you how to use Weaviate Cloud to:

- [Quick tour of Weaviate](/weaviate/tutorials/quick-tour-of-weaviate): This tutorial will show you how to use Weaviate Cloud to:

#### rbac

Learn how to set up RBAC (Role Based Access Control) in Weaviate

- [Setting up RBAC in Weaviate](/weaviate/tutorials/rbac): Learn how to set up RBAC (Role Based Access Control) in Weaviate

#### spark-connector

Discover Spark connector integration with Weaviate for large data processing.

- [Load data into Weaviate with Spark](/weaviate/tutorials/spark-connector): Discover Spark connector integration with Weaviate for large data processing.

#### tls-ssl

Learn the various techniques to secure your Weaviate deployment and go from Zero to Hero!

- [Securing Weaviate with SSL/TLS](/weaviate/tutorials/tls-ssl): Learn the various techniques to secure your Weaviate deployment and go from Zero to Hero!

#### tokenization

What you'll learn

- [Configure tokenization for keyword search](/weaviate/tutorials/tokenization): What you'll learn

#### vector-indexing-deep-dive

Learn how to configure and tune Weaviate's vector indexes for your specific use case.

- [Select & configure vector indexes](/weaviate/tutorials/vector-indexing-deep-dive): Learn how to configure and tune Weaviate's vector indexes for your specific use case.

#### vector-provision-options

Explore vector provisioning options in Weaviate to tailor your data setup.

- [Imports - Vector provision options](/weaviate/tutorials/vector-provision-options): Explore vector provisioning options in Weaviate to tailor your data setup.

#### vectorizer-migration

Learn two approaches to migrate from one vectorizer to another in Weaviate without service interruption

- [Switching vectorizers in Weaviate](/weaviate/tutorials/vectorizer-migration): Learn two approaches to migrate from one vectorizer to another in Weaviate without service interruption

#### wikipedia

Learn to use Wikipedia with Weaviate for enriched data sources and insights.

- [Wikipedia with custom vectors](/weaviate/tutorials/wikipedia): Learn to use Wikipedia with Weaviate for enriched data sources and insights.

## tags

- [Tags](/tags)

### aws

- [One doc tagged with "AWS"](/tags/aws)

### cohere

- [One doc tagged with "Cohere"](/tags/cohere)

### col-pali

- [One doc tagged with "ColPali"](/tags/col-pali)

### generative-search

- [2 docs tagged with "Generative Search"](/tags/generative-search)

### google-cloud-marketplace

- [One doc tagged with "Google Cloud Marketplace"](/tags/google-cloud-marketplace)

### hybrid-search

- [One doc tagged with "Hybrid Search"](/tags/hybrid-search)

### installation

- [One doc tagged with "installation"](/tags/installation)

### mistral

- [One doc tagged with "Mistral"](/tags/mistral)

### named-vectors

- [One doc tagged with "Named Vectors"](/tags/named-vectors)

### nvidia

- [One doc tagged with "NVIDIA"](/tags/nvidia)

### personalization-agent

- [2 docs tagged with "Personalization Agent"](/tags/personalization-agent)

### query-agent

- [One doc tagged with "Query Agent"](/tags/query-agent)

### rag

- [2 docs tagged with "RAG"](/tags/rag)

### similarity-search

- [One doc tagged with "Similarity Search"](/tags/similarity-search)

### transformation-agent

- [2 docs tagged with "Transformation Agent"](/tags/transformation-agent)

### weaviate-cloud

- [One doc tagged with "Weaviate Cloud"](/tags/weaviate-cloud)

### weaviate-embeddings

- [One doc tagged with "Weaviate Embeddings"](/tags/weaviate-embeddings)

## agents

Overview of Weaviate AI Agents documentation for personalization, querying, and data transformation agents.

- [Weaviate Agents - Introduction](/agents): Overview of Weaviate AI Agents documentation for personalization, querying, and data transformation agents.

### personalization

Overview of the AI agent that provides personalized recommendations based on user profiles and interaction history.

- [Weaviate Personalization Agent](/agents/personalization): Overview of the AI agent that provides personalized recommendations based on user profiles and interaction history.

#### tutorial-recipe-recommender

Tutorial for creating a recipe recommendation system using the Personalization Agent.

- [Build a recipe recommender with the Personalization Agent](/agents/personalization/tutorial-recipe-recommender): Tutorial for creating a recipe recommendation system using the Personalization Agent.

#### usage

Technical documentation and usage examples for implementing the Personalization Agent.

- [Weaviate Personalization Agent: Usage](/agents/personalization/usage): Technical documentation and usage examples for implementing the Personalization Agent.

### query

Overview of the AI agent that handles complex queries across multiple Weaviate collections with natural language understanding.

- [Weaviate Query Agent: Overview](/agents/query): Overview of the AI agent that handles complex queries across multiple Weaviate collections with natural language understanding.

#### tutorial-ecommerce

Tutorial for creating an e-commerce assistant that answers product and brand queries using the Query Agent.

- [Build an E-Commerce assistant with Query Agents](/agents/query/tutorial-ecommerce): Tutorial for creating an e-commerce assistant that answers product and brand queries using the Query Agent.

#### usage

Technical documentation and usage examples for implementing the Query Agent.

- [Weaviate Query Agent: Usage](/agents/query/usage): Technical documentation and usage examples for implementing the Query Agent.

### recipes

This page contains recipes for common Weaviate operations. You can also check out the original Jupyter Notebooks the recipes where created from.

- [Weaviate Recipes (code examples)](/agents/recipes): This page contains recipes for common Weaviate operations. You can also check out the original Jupyter Notebooks the recipes where created from.

#### personalization-agent-get-started-movies

In this recipe, we will use the new Weaviate PersonalizationAgent to fetch personalized objects from a Weaviate collection, in a user personalized way. This new agentic way of retrieving objects is based on a users persona profile and past interactions with your collection.

- [Build a Weaviate Personalization Agent - Movie Recommender](/agents/recipes/personalization-agent-get-started-movies): In this recipe, we will use the new Weaviate PersonalizationAgent to fetch personalized objects from a Weaviate collection, in a user personalized way. This new agentic way of retrieving objects is based on a users persona profile and past interactions with your collection.

#### personalization-agent-get-started-recipes

In this recipe, we will use the new Weaviate PersonalizationAgent to fetch personalized objects from a Weaviate collection, in a user personalized way. This new agentic way of retrieving objects is based on a users persona profile and past interactions with your collection.

- [Build a Weaviate Personalization Agent - Food Recommender](/agents/recipes/personalization-agent-get-started-recipes): In this recipe, we will use the new Weaviate PersonalizationAgent to fetch personalized objects from a Weaviate collection, in a user personalized way. This new agentic way of retrieving objects is based on a users persona profile and past interactions with your collection.

#### query-agent-get-started

In this recipe, we will be building a simple e-commerce assistant agent with the Weaviate Query Agent. This agent will have access to a number of Weaviate collections, and will be capable of answering complex queries about brands and clothing items, accessing information from each collection.

- [Build A Weaviate Query Agent - The E-Commerce Assistant](/agents/recipes/query-agent-get-started): In this recipe, we will be building a simple e-commerce assistant agent with the Weaviate Query Agent. This agent will have access to a number of Weaviate collections, and will be capable of answering complex queries about brands and clothing items, accessing information from each collection.

#### transformation-agent-get-started

In this recipe, we will use a Weaviate TransformationAgent to enhance our data in Weaviate. We will build an agent that has access to a collection containing a bunch or research papers, their abstracts and titles. We will then use the agent to create additional properties for eaach of our objects in the collection.

- [Build A Weaviate Transformation Agent](/agents/recipes/transformation-agent-get-started): In this recipe, we will use a Weaviate TransformationAgent to enhance our data in Weaviate. We will build an agent that has access to a collection containing a bunch or research papers, their abstracts and titles. We will then use the agent to create additional properties for eaach of our objects in the collection.

#### transformation-agent-retrieval-benchmark

Traditionally, AI system evaluation has relied heavily on human-written evaluation sets. Most notably, this process demands substantial time and resource investment, preventing most developers from creating and properly evaluating their AI systems.

- [Benchmarking Arctic 2.0 vs. Arctic 1.5 with Synthetic RAG Evals](/agents/recipes/transformation-agent-retrieval-benchmark): Traditionally, AI system evaluation has relied heavily on human-written evaluation sets. Most notably, this process demands substantial time and resource investment, preventing most developers from creating and properly evaluating their AI systems.

### transformation

Overview of the AI agent that enhances, enriches and transforms existing data in Weaviate collections.

- [Weaviate Transformation Agent](/agents/transformation): Overview of the AI agent that enhances, enriches and transforms existing data in Weaviate collections.

#### tutorial-enrich-dataset

Tutorial showing how to add new and update existing properties in Weaviate collections using the Transformation Agent.

- [Enrich your dataset with a Transformation Agent](/agents/transformation/tutorial-enrich-dataset): Tutorial showing how to add new and update existing properties in Weaviate collections using the Transformation Agent.

#### usage

Technical documentation and usage examples for implementing the Transformation Agent.

- [Weaviate Transformation Agent: Usage](/agents/transformation/usage): Technical documentation and usage examples for implementing the Transformation Agent.

## cloud

Overview of Weaviate Cloud (WCD) documentation for managed vector database deployment and operations.

- [Weaviate Cloud](/cloud): Overview of Weaviate Cloud (WCD) documentation for managed vector database deployment and operations.

### embeddings

Managed embedding inference service that generates embeddings for data and queries directly from Weaviate Cloud.

- [Weaviate Embeddings](/cloud/embeddings): Managed embedding inference service that generates embeddings for data and queries directly from Weaviate Cloud.

#### administration

Configuration and management settings for Weaviate Embeddings service at the organization level.

- [Administration](/cloud/embeddings/administration): Configuration and management settings for Weaviate Embeddings service at the organization level.

#### models

List of pre-trained embedding models optimized for enterprise retrieval tasks in multiple languages.

- [Choose a model](/cloud/embeddings/models): List of pre-trained embedding models optimized for enterprise retrieval tasks in multiple languages.

#### quickstart

Getting started guide for importing and querying data using the Weaviate Embeddings service.

- [Quickstart](/cloud/embeddings/quickstart): Getting started guide for importing and querying data using the Weaviate Embeddings service.

### faq

Frequently asked questions and answers about Weaviate Cloud (WCD) features, pricing, and troubleshooting.

- [FAQs](/cloud/faq): Frequently asked questions and answers about Weaviate Cloud (WCD) features, pricing, and troubleshooting.

### manage-clusters


#### authentication

Configure authentication options for Weaviate Cloud clusters by adding, updating and deleting API keys.

- [Authentication](/cloud/manage-clusters/authentication): Configure authentication options for Weaviate Cloud clusters by adding, updating and deleting API keys.

#### authorization

Role-Based Access Control (RBAC) configuration guide for Weaviate Cloud clusters.

- [Authorization](/cloud/manage-clusters/authorization): Role-Based Access Control (RBAC) configuration guide for Weaviate Cloud clusters.

#### connect

Multiple connection options and methods for accessing your Weaviate Cloud cluster instances.

- [Connect to Weaviate Cloud](/cloud/manage-clusters/connect): Multiple connection options and methods for accessing your Weaviate Cloud cluster instances.

#### create

Step-by-step guide to create and configure new Sandbox or Shared Cloud clusters.

- [Create a cluster](/cloud/manage-clusters/create): Step-by-step guide to create and configure new Sandbox or Shared Cloud clusters.

#### default-settings

Default configuration settings for Weaviate Cloud clusters.

- [Default cluster settings](/cloud/manage-clusters/default-settings): Default configuration settings for Weaviate Cloud clusters.

#### status

Monitor and check the operational status of your Weaviate Cloud clusters through multiple methods.

- [Cluster status and metrics](/cloud/manage-clusters/status): Monitor and check the operational status of your Weaviate Cloud clusters through multiple methods.

#### upgrade

Manual update process for existing clusters when new Weaviate Database versions are released.

- [Update a cluster](/cloud/manage-clusters/upgrade): Manual update process for existing clusters when new Weaviate Database versions are released.

### platform


#### billing

Billing information for Weaviate Cloud services, including free Sandbox clusters and paid Shared Cloud plans.

- [Billing](/cloud/platform/billing): Billing information for Weaviate Cloud services, including free Sandbox clusters and paid Shared Cloud plans.

#### create-account

How to create and delete user accounts in the Weaviate Cloud console.

- [Manage user accounts](/cloud/platform/create-account): How to create and delete user accounts in the Weaviate Cloud console.

#### multi-factor-auth

Enhanced security setup with multi-factor authentication for Weaviate Cloud browser logins.

- [Multi-factor authentication](/cloud/platform/multi-factor-auth): Enhanced security setup with multi-factor authentication for Weaviate Cloud browser logins.

#### users-and-organizations

Organization-based account structure and organization user management in Weaviate Cloud.

- [Users and organizations](/cloud/platform/users-and-organizations): Organization-based account structure and organization user management in Weaviate Cloud.

#### version

Information about Weaviate Database server versions running on Weaviate Cloud.

- [Server version](/cloud/platform/version): Information about Weaviate Database server versions running on Weaviate Cloud.

### quickstart

Getting started guide for new Weaviate Cloud users to deploy their first cluster.

- [Weaviate Cloud Quickstart](/cloud/quickstart): Getting started guide for new Weaviate Cloud users to deploy their first cluster.

### tools


#### collections-tool

User-friendly interface for creating, managing, and deleting Weaviate collections without coding.

- [Collections tool](/cloud/tools/collections-tool): User-friendly interface for creating, managing, and deleting Weaviate collections without coding.

#### explorer-tool

Graphical interface for browsing collections, examining objects, and inspecting metadata and vectors.

- [Explorer tool](/cloud/tools/explorer-tool): Graphical interface for browsing collections, examining objects, and inspecting metadata and vectors.

#### import-tool

CSV file upload tool that guides you through importing data into new Weaviate Cloud collections.

- [Import tool](/cloud/tools/import-tool): CSV file upload tool that guides you through importing data into new Weaviate Cloud collections.

#### query-agent

The Weaviate Cloud (WCD) Query Agent provides and interactive console for using the Weaviate Query Agent, a pre-built agentic service designed to answer natural language queries based on the data stored in Weaviate Cloud.

- [Query Agent](/cloud/tools/query-agent): The Weaviate Cloud (WCD) Query Agent provides and interactive console for using the Weaviate Query Agent, a pre-built agentic service designed to answer natural language queries based on the data stored in Weaviate Cloud.

#### query-tool

Browser-based GraphQL IDE for interactive querying and testing with Weaviate Cloud clusters.

- [Query tool](/cloud/tools/query-tool): Browser-based GraphQL IDE for interactive querying and testing with Weaviate Cloud clusters.

## contributor-guide

First off, thank you for taking the time to contribute!

- [Open-source at Weaviate](/contributor-guide): First off, thank you for taking the time to contribute!

### getting-started

Getting Started with Contributing to Weaviate

- [Getting Started](/contributor-guide/getting-started): Getting Started with Contributing to Weaviate

#### reporting-bugs

We include brief guidelines below for submitting bug reports. These guidelines are designed to make it easier for the maintainers and the community to understand the report and to quash that bug.

- [Reporting bugs](/contributor-guide/getting-started/reporting-bugs): We include brief guidelines below for submitting bug reports. These guidelines are designed to make it easier for the maintainers and the community to understand the report and to quash that bug.

#### suggesting-enhancements

We love to hear your ideas.

- [Feature requests and enhancements](/contributor-guide/getting-started/suggesting-enhancements): We love to hear your ideas.

### weaviate-clients

There are currently four clients developed for Weaviate's APIs:

- [Weaviate Clients](/contributor-guide/weaviate-clients): There are currently four clients developed for Weaviate's APIs:

### weaviate-core

Here you can find guides on how to work with the Weaviate Database source code.

- [Weaviate Database](/contributor-guide/weaviate-core): Here you can find guides on how to work with the Weaviate Database source code.

#### cicd

Weaviate is not a continuously deployed application, as it is published as releases

- [CICD philosophy](/contributor-guide/weaviate-core/cicd): Weaviate is not a continuously deployed application, as it is published as releases

#### parsing-cross-refs

Guide to parsing cross-references in Weaviate Database for data linking.

- [Parsing objects & resolving references](/contributor-guide/weaviate-core/parsing-cross-refs): Guide to parsing cross-references in Weaviate Database for data linking.

#### setup

This page describes how to run Weaviate from source (git checkout / tarball) locally.

- [Development setup](/contributor-guide/weaviate-core/setup): This page describes how to run Weaviate from source (git checkout / tarball) locally.

#### structure

Package structure

- [Code structure and style](/contributor-guide/weaviate-core/structure): Package structure

#### support-new-runtime-configs

Weaviate supports runtime configuration management, allowing certain environment variables to be updated and read by Weaviate on the fly without the need for restarts. This feature helps you adapt settings in real time and fine-tune your instance based on evolving needs.

- [Runtime configurations](/contributor-guide/weaviate-core/support-new-runtime-configs): Weaviate supports runtime configuration management, allowing certain environment variables to be updated and read by Weaviate on the fly without the need for restarts. This feature helps you adapt settings in real time and fine-tune your instance based on evolving needs.

#### tests

Testing philosophy

- [Tests](/contributor-guide/weaviate-core/tests): Testing philosophy

### weaviate-docs

Complete guide for contributing to Weaviate's documentation

- [Weaviate Documentation](/contributor-guide/weaviate-docs): Complete guide for contributing to Weaviate's documentation

#### development

Complete guide for editing and building Weaviate documentation

- [Setup and editing](/contributor-guide/weaviate-docs/development): Complete guide for editing and building Weaviate documentation

#### llms

As AI tools and language models become increasingly important for developers, optimizing our documentation for LLM consumption ensures that users can get accurate, helpful answers when interacting with AI assistants about Weaviate.

- [Optimizing docs for LLMs](/contributor-guide/weaviate-docs/llms): As AI tools and language models become increasingly important for developers, optimizing our documentation for LLM consumption ensures that users can get accurate, helpful answers when interacting with AI assistants about Weaviate.

#### style-guide

This style guide provides a framework for creating clear, consistent, and user-friendly documentation for Weaviate. It emphasizes practical guidelines to help you write effectively for our audience.

- [Style guidelines](/contributor-guide/weaviate-docs/style-guide): This style guide provides a framework for creating clear, consistent, and user-friendly documentation for Weaviate. It emphasizes practical guidelines to help you write effectively for our audience.

### weaviate-modules

The Module system in Weaviate is a way to extend Weaviate's functionality.

- [Weaviate module system](/contributor-guide/weaviate-modules): The Module system in Weaviate is a way to extend Weaviate's functionality.

#### architecture

This page describes the code-level architecture. The high-level architecture

- [Architecture](/contributor-guide/weaviate-modules/architecture): This page describes the code-level architecture. The high-level architecture

#### how-to-build-a-new-module

If you have your own vectorizer, machine learning or other model that you want to use with Weaviate, you can build your own Weaviate Module.

- [Module creation in a nutshell](/contributor-guide/weaviate-modules/how-to-build-a-new-module): If you have your own vectorizer, machine learning or other model that you want to use with Weaviate, you can build your own Weaviate Module.

## deploy

Deployment overview page

- [Deploying Weaviate](/deploy): Deployment overview page

### configuration

Deploying Weaviate successfully depends on robust, well-considered configuration.

- [Configuration Guides](/deploy/configuration): Deploying Weaviate successfully depends on robust, well-considered configuration.

#### async-rep

Introduced to GA in the 1.29 release, Async Replication is a mechanism used to ensure eventual consistency across nodes in a distributed cluster. It works as a background process that automatically keeps nodes in sync without requiring user queries. Previously, consistency was achieved through "read repair" which involved nodes comparing data during a read request and exchanging missing or outdated information. This approach guarantees eventual consistency without requiring read operations.

- [Async Replication](/deploy/configuration/async-rep): Introduced to GA in the 1.29 release, Async Replication is a mechanism used to ensure eventual consistency across nodes in a distributed cluster. It works as a background process that automatically keeps nodes in sync without requiring user queries. Previously, consistency was achieved through "read repair" which involved nodes comparing data during a read request and exchanging missing or outdated information. This approach guarantees eventual consistency without requiring read operations.

#### authentication

Authentication and authorization are closely related concepts, and sometimes abbreviated as AuthN and AuthZ. Authentication (AuthN) is the process of verifying the identity of a user, while authorization (AuthZ) is the process of determining what permissions the user has.

- [Authentication](/deploy/configuration/authentication): Authentication and authorization are closely related concepts, and sometimes abbreviated as AuthN and AuthZ. Authentication (AuthN) is the process of verifying the identity of a user, while authorization (AuthZ) is the process of determining what permissions the user has.

#### authorization

Authentication and authorization are closely related concepts, and sometimes abbreviated as AuthN and AuthZ. Authentication (AuthN) is the process of verifying the identity of a user, while authorization (AuthZ) is the process of determining what permissions the user has.

- [Authorization](/deploy/configuration/authorization): Authentication and authorization are closely related concepts, and sometimes abbreviated as AuthN and AuthZ. Authentication (AuthN) is the process of verifying the identity of a user, while authorization (AuthZ) is the process of determining what permissions the user has.

#### authz-authn

This section outlines key configuration options for authentication and authorization.

- [Configuration Guides](/deploy/configuration/authz-authn): This section outlines key configuration options for authentication and authorization.

#### backups

Configure and manage backups for Weaviate instances with cloud storage integration.

- [Backups](/deploy/configuration/backups): Configure and manage backups for Weaviate instances with cloud storage integration.

#### configuring-rbac

Role-based access control (RBAC) is generally available in Weaviate from version v1.29.

- [Enable and configure RBAC](/deploy/configuration/configuring-rbac): Role-based access control (RBAC) is generally available in Weaviate from version v1.29.

#### env-vars

To configure Weaviate in a Docker or a Kubernetes deployment, you can set these environment variables.

- [Environment variables](/deploy/configuration/env-vars): To configure Weaviate in a Docker or a Kubernetes deployment, you can set these environment variables.
- [Runtime configuration management](/deploy/configuration/env-vars/runtime-config): Weaviate supports runtime configuration management, allowing some configurations to be changed without any further restarts.

#### horizontal-scaling

Weaviate offers two complementary superpowers for scaling your deployment: sharding and replication.

- [Horizontal Scaling Deployment Strategies](/deploy/configuration/horizontal-scaling): Weaviate offers two complementary superpowers for scaling your deployment: sharding and replication.

#### logging

Weaviate produces structured logs that provide visibility into system operations, help with troubleshooting, and support security auditing.

- [Logging](/deploy/configuration/logging): Weaviate produces structured logs that provide visibility into system operations, help with troubleshooting, and support security auditing.

#### meta

You can retrieve metadata about the Weaviate instance, such as:

- [Cluster metadata](/deploy/configuration/meta): You can retrieve metadata about the Weaviate instance, such as:

#### monitoring

Weaviate can expose Prometheus-compatible metrics for monitoring. A standard

- [Monitoring](/deploy/configuration/monitoring): Weaviate can expose Prometheus-compatible metrics for monitoring. A standard

#### nodes

You can retrieve information about individual nodes in a Weaviate cluster. The query can be for the entire cluster, or for a particular collection.

- [Cluster node data](/deploy/configuration/nodes): You can retrieve information about individual nodes in a Weaviate cluster. The query can be for the entire cluster, or for a particular collection.

#### oidc

If OpenID Connect (OIDC) authentication is enabled, its details will be available through the /v1/.well-known/openid-configuration endpoint.

- [OIDC Configuration](/deploy/configuration/oidc): If OpenID Connect (OIDC) authentication is enabled, its details will be available through the /v1/.well-known/openid-configuration endpoint.

#### persistence

When running Weaviate with Docker or Kubernetes, you can persist its data by mounting a volume to store the data outside of the containers. Doing so will cause the Weaviate instance to also load the data from the mounted volume when it is restarted.

- [Persistence](/deploy/configuration/persistence): When running Weaviate with Docker or Kubernetes, you can persist its data by mounting a volume to store the data outside of the containers. Doing so will cause the Weaviate instance to also load the data from the mounted volume when it is restarted.

#### replica-movement

Beyond setting the initial replication factor, you can actively manage the placement of shard replicas within your Weaviate cluster. This is useful for rebalancing data after scaling, decommissioning nodes, or optimizing data locality. Replica movement is managed through a set of dedicated RESTful API endpoints or through the client library API described below.

- [Replica movement](/deploy/configuration/replica-movement): Beyond setting the initial replication factor, you can actively manage the placement of shard replicas within your Weaviate cluster. This is useful for rebalancing data after scaling, decommissioning nodes, or optimizing data locality. Replica movement is managed through a set of dedicated RESTful API endpoints or through the client library API described below.

#### replication

Weaviate instances can be replicated. Replication can improve read throughput, improve availability, and enable zero-downtime upgrades.

- [Replication](/deploy/configuration/replication): Weaviate instances can be replicated. Replication can improve read throughput, improve availability, and enable zero-downtime upgrades.

#### status

Various cluster statuses are available in Weaviate.

- [Status](/deploy/configuration/status): Various cluster statuses are available in Weaviate.

#### telemetry

In order to better understand community needs, Weaviate collects some telemetry data. This data helps Weaviate to identify usage trends and improve our software for our users. Weaviate collects this information by default, but you can disable telemetry at any time.

- [Telemetry](/deploy/configuration/telemetry): In order to better understand community needs, Weaviate collects some telemetry data. This data helps Weaviate to identify usage trends and improve our software for our users. Weaviate collects this information by default, but you can disable telemetry at any time.

#### tenant-offloading

Tenants can be offloaded to cold storage to reduce memory and disk usage, and onloaded back when needed.

- [Tenant Offloading](/deploy/configuration/tenant-offloading): Tenants can be offloaded to cold storage to reduce memory and disk usage, and onloaded back when needed.

### faqs

Looking for guidance on deploying Weaviate in a production environment? Whether you're scaling up from a proof-of-concept to an enterprise-wide implementation, migrating from another solution, or optimizing for specific workloads, you'll find practical answers to streamline your deployment process. Our goal is to help you achieve reliable performance, maintain data integrity, and minimize operational overhead as you harness the power of vector search for your applications!

- [Deployment FAQs](/deploy/faqs): Looking for guidance on deploying Weaviate in a production environment? Whether you're scaling up from a proof-of-concept to an enterprise-wide implementation, migrating from another solution, or optimizing for specific workloads, you'll find practical answers to streamline your deployment process. Our goal is to help you achieve reliable performance, maintain data integrity, and minimize operational overhead as you harness the power of vector search for your applications!

#### troubleshooting

So you've deployed Weaviate and you're fully immersed in the world of vectors when suddenly you encounter a puzzling mystery. This page will serve as your handbook for when things go awry in "Vector Land!"

- [Deployment Troubleshooting Guide](/deploy/faqs/troubleshooting): So you've deployed Weaviate and you're fully immersed in the world of vectors when suddenly you encounter a puzzling mystery. This page will serve as your handbook for when things go awry in "Vector Land!"

### installation-guides

Weaviate is available as a hosted service, Weaviate Cloud (WCD), or as a self managed instance. If you manage your own instance, you can host it locally or with a cloud provider. Self-managed instances use the same Weaviate Database as WCD.

- [How to install Weaviate](/deploy/installation-guides): Weaviate is available as a hosted service, Weaviate Cloud (WCD), or as a self managed instance. If you manage your own instance, you can host it locally or with a cloud provider. Self-managed instances use the same Weaviate Database as WCD.

#### aws-marketplace

Install a Weaviate Shared Cloud instance through the AWS Marketplace for quick cloud deployment.

- [Marketplace - Weaviate Shared Cloud](/deploy/installation-guides/aws-marketplace): Install a Weaviate Shared Cloud instance through the AWS Marketplace for quick cloud deployment.

#### docker-installation

Weaviate supports deployment with Docker.

- [Docker](/deploy/installation-guides/docker-installation): Weaviate supports deployment with Docker.

#### eks

Deploy Weaviate on EKS using the AWS CLI

- [Self-Managed EKS](/deploy/installation-guides/eks): Deploy Weaviate on EKS using the AWS CLI

#### embedded

Embedded Weaviate is experimental software. APIs and parameters may change.

- [Embedded Weaviate](/deploy/installation-guides/embedded): Embedded Weaviate is experimental software. APIs and parameters may change.

#### gcp-marketplace

Set up Weaviate using Google Cloud Marketplace for simplified deployment.

- [GCP Marketplace - Weaviate Shared Cloud](/deploy/installation-guides/gcp-marketplace): Set up Weaviate using Google Cloud Marketplace for simplified deployment.

#### k8s-installation

<!-- TODO[g-despot] This needs to be replaced with something else

- [Kubernetes](/deploy/installation-guides/k8s-installation): <!-- TODO[g-despot] This needs to be replaced with something else

#### spcs-integration

Snowflake provides a hosted solution, Snowpark Container Services (SPCS), that runs containers inside the Snowflake ecosystem. To configure a Weaviate instance that runs in SPCS, follow the steps on this page.

- [Snowpark Container Services (SPCS)](/deploy/installation-guides/spcs-integration): Snowflake provides a hosted solution, Snowpark Container Services (SPCS), that runs containers inside the Snowflake ecosystem. To configure a Weaviate instance that runs in SPCS, follow the steps on this page.

#### weaviate-cloud

Installing Weaviate Cloud Services

- [Weaviate Cloud](/deploy/installation-guides/weaviate-cloud): Installing Weaviate Cloud Services

### migration

Upgrades

- [Migration and Upgrades](/deploy/migration): Upgrades

#### archive

This page contains the migration guides for older versions of Weaviate. For the most recent migration guides, please refer to the parent migration guide page.

- [Migration Guide: Archive](/deploy/migration/archive): This page contains the migration guides for older versions of Weaviate. For the most recent migration guides, please refer to the parent migration guide page.

#### weaviate-1-25

Assumptions & requirements

- [Weaviate 1.25 migration guide for Kubernetes users](/deploy/migration/weaviate-1-25): Assumptions & requirements

#### weaviate-1-30

This comprehensive guide covers how to migrate existing data to use the BlockMax WAND algorithm for the inverted index in Weaviate v1.30 and above.

- [BlockMax WAND migration guide](/deploy/migration/weaviate-1-30): This comprehensive guide covers how to migrate existing data to use the BlockMax WAND algorithm for the inverted index in Weaviate v1.30 and above.

### production

Deploying Weaviate in a production environment requires careful planning to ensure stability, security, and performance.

- [Production Environments](/deploy/production): Deploying Weaviate in a production environment requires careful planning to ensure stability, security, and performance.

#### aws

This section provides comprehensive guidance for deploying and running Weaviate on Amazon Web Services (AWS). Whether you're setting up a development environment, deploying to production, or integrating with AWS services, you'll find AWS-specific installation guides, tutorials, how-tos, and reference materials tailored for the AWS ecosystem.

- [Deploying Weaviate on AWS](/deploy/production/aws): This section provides comprehensive guidance for deploying and running Weaviate on Amazon Web Services (AWS). Whether you're setting up a development environment, deploying to production, or integrating with AWS services, you'll find AWS-specific installation guides, tutorials, how-tos, and reference materials tailored for the AWS ecosystem.
- [AWS: Hardening your EKS deployment](/deploy/production/aws/hardening-eks): Harden your self-hosted Weaviate deployment on Amazon EKS.
- [AWS: Network security - Best practices](/deploy/production/aws/network-security): Expert recommendations for maximizing network security in your Weaviate deployment.

#### kubernetes

Weaviate leverages Kubernetes for scalable, resilient, and production-grade deployments.

- [Kubernetes](/deploy/production/kubernetes): Weaviate leverages Kubernetes for scalable, resilient, and production-grade deployments.
- [Kubernetes: Getting to production](/deploy/production/kubernetes/get-to-production): This guide shows how to get a Weaviate Kubernetes deployment production-ready.
- [Kubernetes: Production readiness self-assessment](/deploy/production/kubernetes/production-readiness): Ensure your Weaviate on Kubernetes cluster is production-ready. Use this self-assessment checklist to review high availability, performance, security, and monitoring.