from typing import Optional

from sqlalchemy import String, create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

engine = create_engine("sqlite:///contacts.db", echo=False)


class Base(DeclarativeBase):
    pass


class Contact(Base):
    __tablename__ = "contacts"

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_name: Mapped[str] = mapped_column(String(50), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(20))
    favorite: Mapped[bool] = mapped_column(default=False)

    def __repr__(self) -> str:
        star = " *" if self.favorite else ""
        return f"{self.first_name} {self.last_name} <{self.email}> {self.phone or 'no phone'}{star}"


# start fresh each run so the demo always starts the same way
Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)


# CREATE
def add_contact(first_name, last_name, email, phone=None):
    with Session(engine) as session:
        try:
            contact = Contact(first_name=first_name, last_name=last_name, email=email, phone=phone)
            session.add(contact)
            session.commit()
            print(f"  Added: {contact}")
        except IntegrityError:
            # email is unique, so a duplicate fails - undo and keep going
            session.rollback()
            print(f"  Could not add {email}: that email already exists")


# READ - all, sorted by last name
def list_contacts():
    with Session(engine) as session:
        return session.query(Contact).order_by(Contact.last_name, Contact.first_name).all()


# READ - one, returns None if not found
def find_contact(email):
    with Session(engine) as session:
        return session.query(Contact).filter_by(email=email).first()


# UPDATE
def update_phone(email, new_phone):
    with Session(engine) as session:
        contact = session.query(Contact).filter_by(email=email).first()
        if contact is None:
            print(f"  {email} not found")
            return
        old_phone = contact.phone or "none"
        contact.phone = new_phone  # just change the attribute, SQLAlchemy writes the UPDATE
        session.commit()
        print(f"  Updated {email}: {old_phone} -> {new_phone}")


# UPDATE - flip True/False
def toggle_favorite(email):
    with Session(engine) as session:
        contact = session.query(Contact).filter_by(email=email).first()
        if contact is None:
            print(f"  {email} not found")
            return
        contact.favorite = not contact.favorite
        status = "is now a favorite" if contact.favorite else "is no longer a favorite"
        session.commit()
        print(f"  {email} {status}")


# DELETE
def delete_contact(email):
    with Session(engine) as session:
        contact = session.query(Contact).filter_by(email=email).first()
        if contact is None:
            print(f"  {email} not found")
            return
        session.delete(contact)
        session.commit()
        print(f"  Deleted {email}")


def print_contacts(title):
    print(f"\n=== {title} ===")
    for contact in list_contacts():
        print(f"  {contact}")


# Demo
print("=== Adding Contacts ===")
add_contact("Maria", "Santos", "maria@email.com", "555-123-4567")
add_contact("James", "Chen", "james@email.com")
add_contact("Aisha", "Johnson", "aisha@email.com", "555-987-6543")
add_contact("David", "Kim", "david@email.com")
add_contact("Sofia", "Alvarez", "sofia@email.com", "555-222-3333")
add_contact("Maria", "Copy", "maria@email.com")  # duplicate email on purpose

print_contacts("All Contacts (by last name)")

print("\n=== Find ===")
print(f"  {find_contact('aisha@email.com')}")
print(f"  Looking up nobody@email.com: {find_contact('nobody@email.com')}")

print("\n=== Update Phone ===")
update_phone("james@email.com", "555-444-5555")
update_phone("nobody@email.com", "555-000-0000")

print("\n=== Toggle Favorites ===")
toggle_favorite("maria@email.com")
toggle_favorite("david@email.com")
toggle_favorite("david@email.com")  # flips back to False

print("\n=== Delete ===")
delete_contact("sofia@email.com")

print_contacts("Contacts After Changes (* = favorite)")
