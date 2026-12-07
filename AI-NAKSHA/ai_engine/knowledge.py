"""Built-in study notes so Learning Copilot gives useful answers even with NO API key (works offline).
The content is curated and static. For any other topic, the real AI (API key) is needed."""
import re

TOPICS = [
 dict(id="java-intro", lang="java", title="Java basics",
  kw=["java", "jvm", "jdk", "jre", "bytecode", "javac", "hello world", "main method", "what is java", "scanner"],
  explain=r'''Java is a general-purpose, object-oriented programming language.
You write source code in a .java file. The compiler (javac) turns it into bytecode (.class file). The Java Virtual Machine (JVM) runs that bytecode, so the same program works on Windows, Linux and Mac.

A minimal program:
```java
public class Hello {
    public static void main(String[] args) {
        System.out.println("Hello, NAKSHA!");
    }
}
```
- The public class name must match the file name (Hello.java).
- main is where the program starts.
- System.out.println prints a line.

Run it: `javac Hello.java` then `java Hello`.

Basic types: int (whole numbers), double (decimals), boolean (true/false), char (one character), String (text).''',
  notes=["Source (.java) -> javac -> bytecode (.class) -> JVM runs it", "JDK = tools to develop (has the compiler). JRE/JVM = runs programs", "Every program starts at public static void main(String[] args)", "Java is statically typed: declare the type, for example int age = 17;", "Statements end with ; and blocks use { }"],
  cards=[("What does JVM stand for?", "Java Virtual Machine. It runs Java bytecode."), ("Which command compiles Hello.java?", "javac Hello.java"), ("What is bytecode?", "The platform-independent compiled form of Java code, stored in .class files."), ("Which method is the entry point?", "public static void main(String[] args)")],
  mcq=[("Which tool compiles Java source code?", ["java", "javac", "jvm", "jdb"], 1), ("Java source files use which extension?", [".class", ".jav", ".java", ".js"], 2), ("Which of these is a primitive type?", ["String", "int", "Scanner", "ArrayList"], 1)],
  practice=["Write a program that prints your name and favourite subject on two lines.", "Declare an int, a double and a String variable and print all three.", "Read two numbers with Scanner and print their sum."],
  hint="Start with the main method. Declare the variables you need, then print. Compile with javac and fix the first error shown, one at a time."),

 dict(id="java-oop", lang="java", ambiguous=True, title="Object-oriented programming in Java",
  kw=["oop", "oops", "object oriented", "object-oriented", "class", "classes", "object", "objects", "inheritance", "polymorphism", "encapsulation", "abstraction", "constructor", "constructors", "interface", "interfaces", "extends", "override"],
  explain=r'''OOP organises code as objects. An object has data (fields) and behaviour (methods). A class is the blueprint; an object is one thing built from it.

```java
class Animal {
    String name;
    Animal(String name) { this.name = name; }          // constructor
    void speak() { System.out.println(name + " makes a sound"); }
}
class Dog extends Animal {                              // inheritance
    Dog(String name) { super(name); }
    @Override
    void speak() { System.out.println(name + " barks"); }   // polymorphism
}
public class Main {
    public static void main(String[] args) {
        Animal a = new Dog("Bruno");
        a.speak();    // prints: Bruno barks
    }
}
```
The four big ideas:
1. Encapsulation: keep fields private and give access through getters/setters.
2. Inheritance: a subclass reuses a parent class with extends.
3. Polymorphism: the same method call behaves differently for different objects.
4. Abstraction: show what something does and hide how (abstract classes and interfaces).''',
  notes=["Class = blueprint, object = instance made with new", "Constructor has the class name and no return type", "extends = inherit from one class; implements = use an interface", "private fields + public getters/setters = encapsulation", "@Override replaces a parent method in the subclass"],
  cards=[("Class vs object?", "A class is a blueprint. An object is a real instance created from it with new."), ("Which keyword inherits a class in Java?", "extends"), ("What is polymorphism?", "One method call, different behaviour depending on the actual object."), ("Why make fields private?", "Encapsulation: protect data and control access through methods.")],
  mcq=[("Which keyword creates an object?", ["make", "new", "create", "object"], 1), ("A subclass uses which keyword to inherit?", ["implements", "extends", "inherits", "super"], 1), ("Hiding data behind methods is called...", ["Inheritance", "Encapsulation", "Overloading", "Compilation"], 1)],
  practice=["Create a Student class with name and marks, and a method that prints a report.", "Make a Shape class and Circle and Rectangle subclasses that override area().", "Add a constructor and getters/setters to your Student class."],
  hint="List the data the object needs (fields), then the actions it can do (methods). Write the class first, then create objects in main."),

 dict(id="java-collections", lang="java", title="Java collections (ArrayList, HashMap)",
  kw=["collection", "collections", "arraylist", "array list", "hashmap", "hashset", "generics", "collections framework", "list interface"],
  explain=r'''Collections store many values. Two you will use all the time:
- ArrayList: an ordered, resizable list.
- HashMap: key -> value pairs (like a dictionary).

```java
import java.util.*;

public class Demo {
    public static void main(String[] args) {
        List<String> names = new ArrayList<>();
        names.add("Asha");
        names.add("Ravi");
        for (String n : names) System.out.println(n);

        Map<String, Integer> marks = new HashMap<>();
        marks.put("Maths", 90);
        System.out.println(marks.get("Maths"));    // 90
    }
}
```
The part in < > is the type of items (generics). Collections hold objects, so use Integer instead of int inside them.''',
  notes=["ArrayList: add, get(i), remove, size()", "HashMap: put(key, value), get(key), containsKey(key)", "HashSet keeps unique values only", "Use generics: List<String> not a raw List", "Import with import java.util.*;"],
  cards=[("ArrayList vs array?", "An array has a fixed size. An ArrayList grows and shrinks."), ("How do you add to a HashMap?", "map.put(key, value)"), ("What does HashSet guarantee?", "No duplicate elements.")],
  mcq=[("Which collection stores key-value pairs?", ["ArrayList", "HashSet", "HashMap", "Stack"], 2), ("How do you get the number of items in a list?", ["list.length", "list.size()", "list.count()", "len(list)"], 1)],
  practice=["Store 5 marks in an ArrayList and print the average.", "Count how many times each word appears using a HashMap."],
  hint="Choose the collection first: need order and duplicates? List. Need lookup by key? Map. Need unique values? Set."),

 dict(id="java-exceptions", lang="java", ambiguous=True, title="Exception handling",
  kw=["exception", "exceptions", "try catch", "try-catch", "throw", "throws", "finally", "error handling"],
  explain=r'''An exception is an error that happens while the program runs. Handling it stops the program from crashing.

```java
try {
    int x = 10 / 0;                      // causes ArithmeticException
} catch (ArithmeticException e) {
    System.out.println("Cannot divide by zero");
} finally {
    System.out.println("This always runs");
}
```
- try: code that might fail.
- catch: what to do if it fails.
- finally: cleanup that always runs.
- throw creates an exception yourself. throws on a method says it may pass one on.
- Checked exceptions (like IOException) must be handled. Unchecked ones (like NullPointerException) are programming mistakes to fix.''',
  notes=["try / catch / finally structure", "Catch the most specific exception first", "Checked exceptions must be caught or declared with throws", "NullPointerException = using an object that is null", "ArrayIndexOutOfBoundsException = index outside 0..length-1"],
  cards=[("When does finally run?", "Always, whether or not an exception happened."), ("Name an unchecked exception.", "NullPointerException (or ArithmeticException).")],
  mcq=[("Which block always runs?", ["try", "catch", "finally", "throw"], 2)],
  practice=["Read a number from the user and handle the case where they type letters."],
  hint="Put only the risky line inside try. Print the exception message in catch to see what went wrong."),

 dict(id="java-vs-cpp", lang="general", title="Java vs C++",
  kw=["java vs c++", "c++ vs java", "java and c++", "java vs cpp", "cpp vs java", "difference between java and c++", "compare java and c++"],
  explain=r'''Java and C++ are both object-oriented and look similar, but they work differently.

1. How they run: Java compiles to bytecode that the JVM runs, so one program runs on many systems. C++ compiles straight to machine code for one platform, so it is usually faster and closer to the hardware.
2. Memory: Java has a garbage collector that frees unused objects automatically. In C++ you manage memory yourself (new/delete) or use smart pointers.
3. Pointers: C++ has full pointers. Java has references only, which is safer.
4. Inheritance: C++ allows multiple inheritance of classes. Java allows one parent class but many interfaces.
5. Typical uses: Java for web back ends, enterprise software and Android apps. C++ for games, operating systems, embedded devices and performance-critical software.
6. Learning curve: Java is safer for beginners. C++ gives more control and more ways to make mistakes.

The same line in both:
```java
System.out.println("Hi");
```
```cpp
cout << "Hi" << endl;
```''',
  notes=["Java: bytecode + JVM + garbage collection", "C++: native code + manual memory + pointers", "Java: single class inheritance + interfaces", "C++: multiple inheritance, templates, operator overloading", "Both: classes, objects, inheritance, polymorphism"],
  cards=[("Which one has a garbage collector?", "Java."), ("Which one uses pointers directly?", "C++."), ("Which is common for game engines?", "C++.")],
  mcq=[("Which language runs on the JVM?", ["C++", "Java", "C", "Assembly"], 1), ("Who frees memory automatically?", ["C++ compiler", "Java garbage collector", "The OS only", "Nobody"], 1)],
  practice=["Write the same Hello World in Java and C++ and compare them.", "Write a class with two fields in both languages."],
  hint="Compare the same small program in both languages: how it is compiled, how memory is freed, and how types are declared."),

 dict(id="cpp-intro", lang="cpp", title="C++ basics",
  kw=["c++", "cpp", "cout", "cin", "iostream", "g++", "namespace", "hello world", "what is c++"],
  explain=r'''C++ is a fast, general-purpose language used for games, operating systems, embedded systems and high-performance software. It is compiled directly to machine code.

```cpp
#include <iostream>
using namespace std;

int main() {
    cout << "Hello, NAKSHA!" << endl;
    return 0;
}
```
- #include <iostream> brings in input/output.
- using namespace std lets you write cout instead of std::cout.
- main() is where the program starts. return 0 means success.
- cout prints, cin reads input.

Compile and run: `g++ hello.cpp -o hello` then `./hello` (on Windows: `hello.exe`).

Basic types: int, double, char, bool, string.''',
  notes=["Compile with g++ file.cpp -o name", "#include adds libraries (headers)", "cout << prints, cin >> reads", "Every statement ends with ;", "Types: int, double, char, bool, string"],
  cards=[("What does #include <iostream> do?", "Adds input/output support (cin, cout)."), ("How do you print in C++?", "cout << value;"), ("What does return 0 mean in main?", "The program finished successfully.")],
  mcq=[("Which prints to the screen?", ["cin", "cout", "print", "echo"], 1), ("Which command compiles hello.cpp with g++?", ["g++ hello.cpp -o hello", "run hello.cpp", "javac hello.cpp", "python hello.cpp"], 0)],
  practice=["Print your name and age using cout.", "Read two integers with cin and print their sum and product."],
  hint="Write main first, then add variables and cout lines. Compile after every small change and read the first error message."),

 dict(id="cpp-pointers", lang="cpp", title="Pointers and references in C++",
  kw=["pointer", "pointers", "reference", "references", "nullptr", "address of", "dereference", "dangling"],
  explain=r'''A pointer is a variable that stores the memory address of another variable.

```cpp
int x = 10;
int* p = &x;       // p stores the address of x  (& = address-of)
cout << *p;        // 10   (* = go to that address, "dereference")
*p = 20;           // x is now 20

int& r = x;        // r is another name (a reference) for x
r = 30;            // x is now 30

int* q = nullptr;  // points to nothing - never dereference it
```
- & before a variable gives its address. * on a pointer reads or changes the value it points to.
- A reference is a safer alias: it must be set when created and cannot be re-pointed.
- Common mistakes: using an uninitialised pointer, dereferencing nullptr, and using a pointer after the memory was freed (dangling pointer).''',
  notes=["int* p = &x; p holds the address of x", "*p reads/writes the value at that address", "References (int&) are aliases and cannot be null", "Always initialise pointers (use nullptr)", "Never use a pointer after delete"],
  cards=[("What does & do in int* p = &x;?", "Takes the address of x."), ("What does *p do?", "Dereferences the pointer: accesses the value it points to."), ("Pointer vs reference?", "A pointer can be null and re-pointed. A reference cannot.")],
  mcq=[("Which operator gives the address of a variable?", ["*", "&", "->", "::"], 1), ("The null pointer literal in modern C++ is...", ["NULL string", "0x1", "nullptr", "void"], 2)],
  practice=["Write a function swap(int& a, int& b) that swaps two numbers.", "Create a pointer to an int, change the int through the pointer and print it."],
  hint="Draw boxes: one for x with its value, one for p holding an arrow to x. Follow the arrow whenever you see *p."),

 dict(id="cpp-oop", lang="cpp", ambiguous=False, title="Object-oriented programming in C++",
  kw=["oop", "oops", "object oriented", "object-oriented", "class", "classes", "object", "objects", "inheritance", "polymorphism", "encapsulation", "abstraction", "constructor", "constructors", "virtual", "override"],
  explain=r'''A class bundles data and functions. An object is one instance of the class.

```cpp
#include <iostream>
using namespace std;

class Animal {
public:
    virtual void speak() { cout << "Some sound" << endl; }
    virtual ~Animal() {}
};

class Dog : public Animal {          // inheritance
public:
    void speak() override { cout << "Woof" << endl; }
};

int main() {
    Animal* a = new Dog();
    a->speak();      // Woof  (virtual: chosen at run time = polymorphism)
    delete a;
    return 0;
}
```
- public / private control access (encapsulation).
- : public Animal means Dog inherits from Animal.
- virtual lets the correct version run through a base pointer.
- A constructor has the class name and runs when an object is created.''',
  notes=["class Name { public: ... private: ... };", "Constructor = same name as class, no return type", "Inheritance syntax: class Dog : public Animal", "virtual + override = runtime polymorphism", "Give base classes a virtual destructor"],
  cards=[("What makes a method polymorphic in C++?", "Declaring it virtual in the base class."), ("Default access in a class?", "private."), ("How do you write inheritance?", "class Derived : public Base { };")],
  mcq=[("Which keyword enables runtime polymorphism?", ["static", "virtual", "const", "friend"], 1), ("By default, class members are...", ["public", "private", "protected", "global"], 1)],
  practice=["Create a Student class with a constructor and a print() method.", "Make Shape with a virtual area() and Circle and Rectangle subclasses."],
  hint="Decide what data the class holds and what it can do. Keep data private and write public functions to use it."),

 dict(id="cpp-stl", lang="cpp", title="C++ STL: vector, map, sort",
  kw=["stl", "vector", "vectors", "iterator", "iterators", "sort", "algorithm", "algorithms", "unordered_map", "standard template library", "push_back"],
  explain=r'''The Standard Template Library (STL) gives ready-made containers and algorithms.

```cpp
#include <iostream>
#include <vector>
#include <algorithm>
#include <map>
using namespace std;

int main() {
    vector<int> v = {5, 2, 9};
    v.push_back(1);                       // add at the end
    sort(v.begin(), v.end());             // 1 2 5 9
    for (int x : v) cout << x << " ";

    map<string, int> marks;
    marks["Maths"] = 90;
    cout << marks["Maths"];               // 90
}
```
- vector: a resizable array (size(), push_back, v[i]).
- map: key -> value, sorted by key. unordered_map is the faster hash version.
- sort, find, reverse and more live in <algorithm>.''',
  notes=["vector<int> v; v.push_back(x); v.size();", "sort(v.begin(), v.end()) sorts ascending", "map<K,V> stores sorted key-value pairs", "Range-for: for (int x : v)", "#include <vector>, <map>, <algorithm>"],
  cards=[("How do you add an element to a vector?", "v.push_back(value);"), ("How do you sort a vector?", "sort(v.begin(), v.end());"), ("map vs unordered_map?", "map is sorted by key; unordered_map uses hashing and is usually faster.")],
  mcq=[("Which container is a resizable array?", ["array[]", "vector", "pair", "tuple"], 1), ("Which header has sort()?", ["<vector>", "<algorithm>", "<iostream>", "<string>"], 1)],
  practice=["Read 5 numbers into a vector and print the largest.", "Count word frequency with a map<string,int>."],
  hint="Pick the container (vector for lists, map for lookup), include its header, then use the member functions like push_back and size."),

 dict(id="cpp-memory", lang="cpp", title="Memory management in C++",
  kw=["new and delete", "delete", "heap", "stack memory", "memory leak", "smart pointer", "smart pointers", "unique_ptr", "shared_ptr", "dynamic memory", "memory management", "malloc", "free"],
  explain=r'''C++ has two main memory areas:
- Stack: automatic. Local variables live here and vanish at the end of their block.
- Heap: manual. You ask for memory with new and must give it back with delete.

```cpp
int* p = new int(42);    // allocate on the heap
cout << *p;
delete p;                // release it (forget this = memory leak)

int* arr = new int[5];
delete[] arr;            // arrays use delete[]
```
Modern C++ prefers smart pointers that free memory for you:
```cpp
#include <memory>
auto p = make_unique<int>(42);   // freed automatically when p goes out of scope
```
Common bugs: memory leak (forgot delete), double delete, and using a pointer after delete.''',
  notes=["Stack = automatic, heap = new/delete", "Every new needs one delete (delete[] for arrays)", "Prefer unique_ptr / shared_ptr in modern C++", "Memory leak = allocated but never freed", "Do not use a pointer after delete"],
  cards=[("What does new do?", "Allocates memory on the heap and returns its address."), ("What is a memory leak?", "Heap memory that was never released."), ("Why use unique_ptr?", "It frees the memory automatically.")],
  mcq=[("Which keyword releases memory created with new?", ["free", "delete", "remove", "release"], 1), ("Local variables are stored on the...", ["heap", "stack", "disk", "register file only"], 1)],
  practice=["Allocate an int with new, print it and delete it.", "Rewrite that program with make_unique."],
  hint="For every new, find the matching delete. If you can, use make_unique and let C++ clean up."),

 dict(id="py-basics", lang="py", title="Python basics",
  kw=["python", "python basics", "variable", "variables", "list", "lists", "function", "functions", "loop", "loops", "for loop", "def"],
  explain=r'''Python is beginner-friendly: no semicolons, and indentation shows structure.

```python
name = "Asha"               # variable
marks = [80, 90, 70]        # list

def average(nums):          # function
    return sum(nums) / len(nums)

for m in marks:             # loop
    print(m)

if average(marks) >= 75:    # decision
    print("Good")
print(average(marks))       # 80.0
```
- Variables need no type declaration.
- Lists hold many values: marks[0] is the first.
- def defines a function. return sends a value back.
- Indentation (4 spaces) marks what is inside the loop, if or function.''',
  notes=["Indentation is part of the syntax", "list: append, len, index from 0", "def name(params): ... return value", "for item in items: ...", "== compares, = assigns"],
  cards=[("How do you define a function?", "def name(parameters): then an indented body."), ("Index of the first list item?", "0")],
  mcq=[("What does len([1,2,3]) return?", ["2", "3", "4", "Error"], 1), ("Which keyword defines a function?", ["func", "def", "function", "lambda only"], 1)],
  practice=["Write a function that returns the largest number in a list.", "Print the multiplication table of 7 with a loop."],
  hint="Say the steps in plain words first, then turn each step into one line of Python."),

 dict(id="ml-overfitting", lang="ml", title="Overfitting and underfitting",
  kw=["overfitting", "underfitting", "overfit", "underfit", "bias variance", "generalization", "generalisation", "train test split"],
  explain=r'''Overfitting: the model memorises the training data, including noise, so it does great on training data but badly on new data.
Underfitting: the model is too simple to learn the pattern, so it does badly on both.

How to spot it: compare training score with test (validation) score. A big gap = overfitting.

How to reduce overfitting:
1. Use more training data.
2. Use a simpler model.
3. Regularisation (penalise complexity).
4. Early stopping and dropout (for neural networks).
5. Cross-validation to check performance on several splits.

Always keep a separate test set that the model never sees during training. A common split is 80% train / 20% test.''',
  notes=["Overfit: high train score, low test score", "Underfit: low on both", "Fixes: more data, simpler model, regularisation, cross-validation", "Keep a test set untouched until the end", "80/20 is a common split"],
  cards=[("Sign of overfitting?", "High training accuracy but much lower test accuracy."), ("Name two ways to reduce it.", "More data and regularisation (or a simpler model).")],
  mcq=[("Overfitting means the model...", ["is too simple", "memorises training data", "has no data", "is always accurate"], 1)],
  practice=["Train a decision tree with different depths and compare train and test accuracy."],
  hint="Plot training and test scores against model complexity. The best model is where test score peaks."),

 dict(id="ml-supervised", lang="ml", title="Supervised vs unsupervised learning",
  kw=["supervised", "unsupervised", "classification", "regression", "clustering", "machine learning", "labels"],
  explain=r'''Supervised learning learns from labelled examples (input + correct answer).
- Classification predicts a category (spam / not spam).
- Regression predicts a number (house price).

Unsupervised learning finds structure in data without labels.
- Clustering groups similar items (customer segments).
- Dimensionality reduction simplifies data while keeping the important parts.

Typical workflow: collect data -> clean it -> split into train/test -> train a model -> evaluate (accuracy, precision, recall) -> improve -> deploy.''',
  notes=["Supervised = labels, unsupervised = no labels", "Classification = category, regression = number", "Clustering = grouping similar items", "Accuracy = correct predictions / total", "Always evaluate on unseen test data"],
  cards=[("Classification vs regression?", "Classification predicts a category; regression predicts a number."), ("Is clustering supervised?", "No, it is unsupervised.")],
  mcq=[("Which is a supervised task?", ["Clustering", "Classification", "Dimensionality reduction", "Anomaly search"], 1)],
  practice=["List three real examples each of classification and regression."],
  hint="Ask: do I have the correct answers (labels) for my training data? If yes, supervised."),
]

FOOT = "\n\n_Built-in study notes (work offline). Add an API key (SET_API_KEY.bat) for AI answers on any topic._"


WEAK = {"java", "c++", "cpp", "python"}


def _has(t, k):
    return re.search(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])", t) is not None


def _lang(t):
    if re.search(r"c\+\+|(?<![a-z])cpp(?![a-z])|\bstl\b|g\+\+|nullptr|std::|#include|iostream", t): return "cpp"
    if re.search(r"\bjava\b|\bjvm\b|\bjdk\b|arraylist|system\.out|public static void", t): return "java"
    if re.search(r"\bpython\b|\bdef\b|print\(", t): return "py"
    return None


def detect_topic(text):
    t = text.lower(); lang = _lang(t); best, score = None, 0
    for tp in TOPICS:
        s = sum(1 if k in WEAK else 2 for k in tp["kw"] if _has(t, k))   # the bare language name is a weak signal
        if not s: continue
        if lang and tp["lang"] == lang: s += 3
        if tp["id"] == "java-vs-cpp" and "java" in t and ("c++" in t or "cpp" in t): s += 8
        if s > score: best, score = tp, s
    return best, lang


def _mcq(tp):
    out = []
    for i, (q, opts, a) in enumerate(tp["mcq"], 1):
        out.append(f"Q{i}. {q}\n" + "\n".join(f"  {'ABCD'[j]}) {o}" for j, o in enumerate(opts)) + f"\n  Answer: {'ABCD'[a]}) {opts[a]}")
    return "\n\n".join(out)


RULES = [
 (r"^\s*(//|/\*|\*(\s|/)|#(?!include))", "A comment: ignored by the computer, written for humans."),
 (r"^\s*#include", "Includes a library header so you can use its features (for example <iostream> gives input/output)."),
 (r"using\s+namespace\s+std", "Lets you write cout instead of std::cout."),
 (r"^\s*import\s", "Imports a library or package so its classes can be used."),
 (r"^\s*((public|private|protected)\s+)?(abstract\s+)?(class|interface|struct)\s+\w+", "Declares a class (a blueprint for objects), interface or struct."),
 (r"public\s+static\s+void\s+main|\bint\s+main\s*\(", "The main method: the program starts running here."),
 (r"System\.out\.print", "Prints to the screen (Java)."),
 (r"\bcout\b", "Prints to the screen (C++ output stream)."),
 (r"\bcin\b", "Reads a value typed by the user (C++)."),
 (r"\bScanner\b", "Scanner reads keyboard input (Java)."),
 (r"\bfor\b\s*(\(|\w+\s+in\b)", "A for loop: repeats the block several times, or once for each item."),
 (r"\bwhile\b", "A while loop: repeats as long as the condition is true."),
 (r"\belse\s+if\b|\belif\b", "Another condition, checked only if the earlier ones were false."),
 (r"\bif\b", "A decision: the block runs only when the condition is true."),
 (r"\belse\b", "Runs when the if condition above was false."),
 (r"\btry\b", "Start of a block where errors are expected and handled."),
 (r"\bcatch\b|\bexcept\b", "Handles an error raised in the try block."),
 (r"\breturn\b", "Sends a value back to the caller and ends the method/function."),
 (r"\bnew\s+\w+", "Creates a new object in memory."),
 (r"\bdelete\b", "Frees memory that was created with new (C++)."),
 (r"\bextends\b|class\s+\w+\s*:\s*(public|private)", "Inheritance: this class reuses another class."),
 (r"\b(vector|ArrayList|HashMap|List|Map|map)\s*<", "A collection that holds many values; the part in < > is the type of the items."),
 (r"\bdef\s+\w+", "Defines a function (Python)."),
 (r"\bprint\s*\(", "Prints to the screen (Python)."),
 (r"\b(int|long|short|double|float|char|boolean|bool|String|string|auto|var)\b[\s\*&]+\w+\s*(=|;|\[)", "Declares a variable (and may give it a first value)."),
]


def _looks_like_code(t):
    return bool(re.search(r"[;{}]|#include|\bdef\b|print\(|\bclass\b", t))


def explain_code(text):
    out = ["Here is a line-by-line walk-through. Read each line, then try to say it in your own words:", ""]
    n = 0
    for i, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if not s or re.match(r"^[\{\}];?$", s): continue
        why = next((w for pat, w in RULES if re.search(pat, line)), "Updates a value or calls a method. Ask: what value is created or changed here?")
        out.append(f"Line {i}: {s[:90]}\n    -> {why}")
        n += 1
        if n >= 30:
            out.append("(Only the first 30 lines are explained. Paste the rest in a second message.)"); break
    out.append("\nTip: run the code, then change one value at a time to see what changes.")
    return "\n".join(out)


TIPS = {
 "java": ["Compare Strings with .equals(), not ==.", "Array and list indexes run from 0 to length-1.", "NullPointerException: you used an object that is still null.", "Java is case-sensitive: String is not string. The public class name must match the file name."],
 "cpp": ["Initialise variables and pointers before using them.", "Check vector/array indexes: valid range is 0 to size-1.", "Use == for comparing and = for assigning.", "Every new needs a delete (or use make_unique). Never use a pointer after delete."],
 "py": ["Check indentation: it decides what is inside a loop, if or function.", "Use == to compare and = to assign.", "range(n) stops at n-1 (off-by-one errors).", "A list index starts at 0."],
}


def debug_code(text):
    found = []
    for a, b, name in (("{", "}", "curly braces { }"), ("(", ")", "round brackets ( )"), ("[", "]", "square brackets [ ]")):
        x, y = text.count(a), text.count(b)
        if x != y: found.append(f"Unbalanced {name}: {x} opening and {y} closing. Every one must be closed.")
    lang = _lang(text.lower())
    for i, ln in enumerate(text.splitlines(), 1):
        s = ln.strip()
        if not s or s.startswith(("//", "/*", "*", "#")): continue
        if lang == "py":
            if re.match(r"^(def|if|elif|else|for|while|class|try|except|finally)\b", s) and not s.endswith(":"):
                found.append(f"Line {i}: `{s[:60]}` may be missing a colon (:) at the end.")
        else:
            decl = re.match(r"^(int|long|double|float|char|boolean|bool|String|string|auto)\b[^;{}()]*=[^;{}]*$", s)
            stmt = re.match(r"^(System\.out\.print\w*|cout|cin|return)\b[^;{}]*$", s)
            if (decl or stmt) and not s.endswith((";", "{", "}", ",", "(", "+", "&&", "||", "<<")):
                found.append(f"Line {i}: `{s[:60]}` may be missing a semicolon (;) at the end.")
    head = "Quick check results (hints, not guaranteed bugs):" if found else "The quick check found no obvious syntax problems (balanced brackets, no missing semicolons spotted)."
    body = "\n".join("- " + f for f in found)
    tips = TIPS.get(lang or "java") if lang else TIPS["java"] + TIPS["cpp"][:2]
    return head + ("\n" + body if body else "") + "\n\nCommon causes to check next:\n" + "\n".join("- " + t for t in tips) + \
        "\n\nTip: read the FIRST error message only, fix it, then compile/run again. One error often causes many others."


def local_answer(mode, text):
    """Return built-in notes for the question, or None if nothing matches."""
    if mode == "debug": return debug_code(text) + FOOT
    if mode == "code" and _looks_like_code(text): return explain_code(text) + FOOT
    tp, lang = detect_topic(text)
    if not tp: return None
    note = ""
    if tp.get("ambiguous") and not lang:
        note = "\n\n(Shown with Java. Add 'C++' to your question to see a C++ version.)"
    if mode in ("explain", "code"): body = tp["explain"]
    elif mode == "summarize": body = f"Summary: {tp['title']}\n" + "\n".join("- " + n for n in tp["notes"])
    elif mode == "notes": body = f"Revision notes: {tp['title']}\n" + "\n".join("- " + n for n in tp["notes"]) + "\n\nQuick check:\n" + "\n".join(f"Q: {q}\nA: {a}" for q, a in tp["cards"][:2])
    elif mode == "mcq": body = f"Practice MCQs: {tp['title']}\n\n" + _mcq(tp)
    elif mode == "practice": body = f"Practice tasks: {tp['title']}\n" + "\n".join(f"{i}. {p}" for i, p in enumerate(tp["practice"], 1))
    elif mode == "flashcards": body = f"Flashcards: {tp['title']}\n\n" + "\n\n".join(f"Q: {q}\nA: {a}" for q, a in tp["cards"])
    elif mode == "hint": body = f"Hint ({tp['title']}): {tp['hint']}"
    else: body = tp["explain"]
    return body + note + FOOT
