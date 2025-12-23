create table posts (
    id serial primary key,
    owner_id int not null,
    title varchar(255) not null,
    content text not null,
    published boolean not null default true,
    created_at timestamp with time zone not null default now(),
    FOREIGN KEY (owner_id) REFERENCES users(id)
);

create table users (
    id serial primary key,
    email varchar(255) not null unique,
    password varchar(255) not null,
    created_at timestamp with time zone not null default now()
);

create table votes (
    post_id int not null,
    user_id int not null,
    primary key (post_id, user_id)
);