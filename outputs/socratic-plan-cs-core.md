# Socratic Question Plan: Core CS Subjects Roadmap (The Big 4)

**Source**: `cs_subjects_roadmap.txt`  
**Bloom's Target**: Understand  
**Nodes**: 4 | **Estimated Time**: 20 min  
**Generated**: 2026-03-27 | **Language**: Hinglish  

---

## Node 1: Object-Oriented Programming (OOP)
**Bloom's**: Understand | **Prerequisites**: none

### Questions
1. **[Clarification]** Jab hum OOPs ki baat karte hain, toh 'mapping real-world entities to code' ka matlab kya hai? Ek example de sakte ho?
2. **[Assumption Probe]** Agar hum OOPs use na karein, toh code modularity aur reusability maintain karne mein kya problem aayegi?

### Pass Gate
> OOP code ko modular and reusable banata hai using real-world objects.

**Pass when**: User can explain how OOP maps real objects to code with an example like 'Bank Account'.

**Red flags**:
- Thinks OOP is just about using classes, doesn't mention modularity.
- Can't give a non-code example of a real-world entity.

---

## Node 2: Database Management Systems (DBMS)
**Bloom's**: Understand | **Prerequisites**: [N1]

### Questions
1. **[Evidence]** DBMS bina normalization ke kyun problem create karega? Iska koi real-life scenario batao.
2. **[Consequence]** Agar ACID properties follow nahi hongi, toh concurrent transactions (jaise ATM withdrawal) mein kya issue ho sakta hai?

### Pass Gate
> DBMS data ko efficiently store aur manage karta hai without data loss or corruption.

**Pass when**: User explains ACID properties in the context of concurrent transactions.

**Red flags**:
- Confuses normalization with just deleting duplicate data.
- Doesn't understand why concurrent transactions need ACID.

---

## Node 3: Operating Systems (OS)
**Bloom's**: Understand | **Prerequisites**: [N2]

### Questions
1. **[Alternative Perspective]** Agar OS na hota, toh ek software hardware se direct kaise baat karta? Ye developer ke liye kitna mushkil hota?
2. **[Meta-Reflection]** Humne multi-threading aur deadlocks ke baare mein baat ki. Ye knowledge backend system build karte waqt kyun zaroori hai?

### Pass Gate
> OS software aur hardware ke beech bridge hai, managing CPU, Memory, and Disk.

**Pass when**: User explains OS as a manager of system resources like memory and threads.

**Red flags**:
- Thinks OS is only for the UI (like Windows or macOS).
- Cannot explain the impact of race conditions on backend stability.

---

## Node 4: Computer Networks (CN)
**Bloom's**: Understand | **Prerequisites**: [N3]

### Questions
1. **[Clarification]** HTTP aur TCP protocols mein basic difference kya hai? Inka role internet communication mein kya hai?
2. **[Consequence]** Agar hum TCP ki jagah UDP use karein for a critical file transfer, toh kya outcome ho sakta hai?

### Pass Gate
> Computer Networks internet ki backbone hai, enabling message transfer via protocols like HTTP/TCP.

**Pass when**: User can differentiate between connection-oriented (TCP) and connectionless (UDP) communication.

**Red flags**:
- Thinks HTTP and TCP are the same thing.
- Doesn't know why packet loss matters in file transfers.
